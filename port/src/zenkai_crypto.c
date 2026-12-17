/* Unencrypted binary v3/v4 saves with checksums and atomic replacement.
 * Legacy v2 decryption is retained only for reading/migration. No version
 * proves ownership or honest progression; checksums detect accidental damage. */
#include "zenkai_crypto.h"
#include "port_pack.h"
#include "../third_party/monocypher/monocypher.c"
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <pthread.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <unistd.h>
#endif

#define ZENKAI_MAX_SAVE (1024 * 1024)
#define HEADER_V2 96
#define HEADER_V3 88
#define SAVE_ID_BYTES 16
#define SAVE_HASH_BYTES 32

static const uint8_t sLegacyReadKey[32] = {
    0xa1,0xe4,0x49,0x78,0xa6,0x8f,0x23,0x59,0xf1,0x32,0xb7,0x04,0x4d,0x9e,0x57,0xc2,
    0xf0,0x36,0xb5,0x8e,0x75,0x1d,0xc7,0xa9,0x0a,0xd6,0x63,0x20,0x51,0xef,0x84,0x3b
};
/* v2: magic[8] | save_id[16] | BLAKE2b-256(plaintext)[32] |
 *     nonce[24] | tag[16] | ciphertext
 * The first 56 bytes, including BOTH metadata values, are AEAD associated
 * data. Thus callers never receive unauthenticated ID/hash values. */
static const uint8_t sMagicV2[8] = {'Z','E','N','K','A','I',0,2};
/* v3: magic[8] | save_id[16] | BLAKE2b-256(payload)[32] |
 * BLAKE2b-256(first 56 header bytes + payload)[32] | binary payload.
 * The unkeyed checksum covers metadata too; it is not authentication. */
static const uint8_t sMagicV3[8] = {'Z','E','N','K','A','I',0,3};
/* v4 uses the same header, followed by eight little-endian record lengths
 * and the concatenated records. The digest identifies gameplay only; the
 * envelope checksum covers every record. */
static const uint8_t sMagicV4[8] = {'Z','E','N','K','A','I',0,4};
static pthread_mutex_t sSaveLock = PTHREAD_MUTEX_INITIALIZER;
/* Set by Save_SetDefaults(), cleared by loading an existing main save or once
 * a new main save has been successfully flushed. A create flag alone cannot
 * distinguish overwrite of an existing game from initialization of a new one. */
static int sNewSavePending;

static int random_bytes(uint8_t *out, size_t size) {
#ifdef _WIN32
    typedef BOOLEAN (WINAPI *RandomFn)(void *, ULONG);
    HMODULE lib = LoadLibraryA("advapi32.dll");
    RandomFn fn = lib ? (RandomFn)(void *)GetProcAddress(lib, "SystemFunction036") : NULL;
    int ok = fn && fn(out, (ULONG)size);
    if (lib) FreeLibrary(lib);
    return ok;
#else
    FILE *f = fopen("/dev/urandom", "rb");
    int ok = f && fread(out, 1, size, f) == size;
    if (f) fclose(f);
    return ok;
#endif
}

static int main_save(const char *path) {
    const char *last = strrchr(path, '/');
#ifdef _WIN32
    const char *back = strrchr(path, '\\');
    if (back && (!last || back > last)) last = back;
#endif
    return strcmp(last ? last + 1 : path, "zenkaipower.sav") == 0;
}

void Port_ZenkaiNewGame(void) {
    pthread_mutex_lock(&sSaveLock);
    sNewSavePending = 1;
    pthread_mutex_unlock(&sSaveLock);
}
void Port_ZenkaiExistingSaveLoaded(void) {
    pthread_mutex_lock(&sSaveLock);
    sNewSavePending = 0;
    pthread_mutex_unlock(&sSaveLock);
}

static void envelope_checksum(uint8_t out[32], const uint8_t *header, const uint8_t *bytes, size_t length) {
    crypto_blake2b_ctx ctx;
    crypto_blake2b_init(&ctx, 32);
    crypto_blake2b_update(&ctx, header, 56);
    crypto_blake2b_update(&ctx, bytes, length);
    crypto_blake2b_final(&ctx, out);
}

typedef struct SaveRecord {
    uint8_t *data;
    size_t size;
} SaveRecord;
typedef struct SaveContents {
    SaveRecord records[ZENKAI_RECORD_COUNT];
    uint8_t id[SAVE_ID_BYTES];
    int hasId;
} SaveContents;

static void contents_free(SaveContents *save) {
    int i;
    for (i = 0; i < ZENKAI_RECORD_COUNT; i++) free(save->records[i].data);
    memset(save, 0, sizeof(*save));
}

static uint32_t read_length(const uint8_t *p) {
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}
static void write_length(uint8_t *p, size_t size) {
    int i;
    for (i = 0; i < 4; i++) p[i] = (uint8_t)(size >> (8*i));
}

/* Validate the complete envelope before returning any record. */
static int load_envelope(const char *path, SaveContents *save) {
    FILE *disk = fopen(path, "rb");
    uint8_t header[HEADER_V2], *bytes = NULL, calculated[SAVE_HASH_BYTES];
    long total, length = 0, header_size;
    size_t offset, gameSize;
    int i, bundle, ok = -1;
    if (!disk) return errno == ENOENT ? 0 : -1;
    if (fseek(disk, 0, SEEK_END) || (total = ftell(disk)) < HEADER_V3 ||
        total > ZENKAI_MAX_SAVE + HEADER_V2 || fseek(disk, 0, SEEK_SET)) goto done;
    if (fread(header, 1, 8, disk) != 8) goto done;
    bundle = !memcmp(header, sMagicV4, 8);
    header_size = bundle || !memcmp(header, sMagicV3, 8) ? HEADER_V3 : !memcmp(header, sMagicV2, 8) ? HEADER_V2 : 0;
    if (!header_size || total < header_size ||
        fread(header + 8, 1, header_size - 8, disk) != (size_t)header_size - 8) goto done;
    length = total - header_size;
    if (length > ZENKAI_MAX_SAVE) goto done;
    bytes = malloc((size_t)length + 1);
    if (!bytes || fread(bytes, 1, (size_t)length, disk) != (size_t)length || ferror(disk)) goto done;
    if (header_size == HEADER_V2) {
        if (crypto_aead_unlock(bytes, header + 80, sLegacyReadKey, header + 56, header,
                               56, bytes, (size_t)length)) goto done;
    } else {
        envelope_checksum(calculated, header, bytes, (size_t)length);
        if (memcmp(calculated, header + 56, sizeof(calculated))) goto done;
    }
    offset = bundle ? 4 * ZENKAI_RECORD_COUNT : 0;
    if (offset > (size_t)length) goto done;
    gameSize = bundle ? read_length(bytes) : (size_t)length;
    if (gameSize > (size_t)length - offset) goto done;
    crypto_blake2b(calculated, sizeof(calculated), bytes + offset, gameSize);
    if (memcmp(calculated, header + 24, sizeof(calculated))) goto done;
    for (i = 0; i < (bundle ? ZENKAI_RECORD_COUNT : 1); i++) {
        size_t size = bundle ? read_length(bytes + 4*i) : gameSize;
        if (size > (size_t)length - offset) goto done;
        if (size) {
            save->records[i].data = malloc(size);
            if (!save->records[i].data) goto done;
            memcpy(save->records[i].data, bytes + offset, size);
            save->records[i].size = size;
        }
        offset += size;
    }
    if (offset != (size_t)length) goto done;
    memcpy(save->id, header + 8, SAVE_ID_BYTES);
    save->hasId = 1;
    ok = 1;
done:
    if (ok != 1) contents_free(save);
    if (bytes) { crypto_wipe(bytes, (size_t)length); free(bytes); }
    crypto_wipe(calculated, sizeof(calculated));
    fclose(disk);
    return ok;
}

static void to_hex(char *out, const uint8_t *bytes, size_t size) {
    static const char digits[] = "0123456789abcdef";
    size_t i;
    for (i = 0; i < size; i++) {
        out[2 * i] = digits[bytes[i] >> 4];
        out[2 * i + 1] = digits[bytes[i] & 15];
    }
    out[2 * size] = 0;
}

static int write_envelope(const char *path, SaveContents *save, int newId) {
    uint8_t header[HEADER_V3], *bytes = NULL;
    char temporary[640];
    FILE *disk = NULL;
    size_t length = 0, offset;
    int i, bundle = 0, ok = 0;
    for (i = 1; i < ZENKAI_RECORD_COUNT; i++) if (save->records[i].size) bundle = 1;
    length = offset = bundle ? 4 * ZENKAI_RECORD_COUNT : 0;
    for (i = 0; i < ZENKAI_RECORD_COUNT; i++) {
        if (save->records[i].size > ZENKAI_MAX_SAVE - length) return 0;
        length += save->records[i].size;
    }
    bytes = malloc(length + 1);
    if (!bytes) goto done;
    for (i = 0; i < ZENKAI_RECORD_COUNT; i++) {
        if (bundle) write_length(bytes + 4*i, save->records[i].size);
        if (save->records[i].size) memcpy(bytes + offset, save->records[i].data, save->records[i].size);
        offset += save->records[i].size;
    }
    memcpy(header, bundle ? sMagicV4 : sMagicV3, 8);
    if (!newId && save->hasId)
        memcpy(header + 8, save->id, SAVE_ID_BYTES);
    else if (!random_bytes(header + 8, SAVE_ID_BYTES)) goto done;
    crypto_blake2b(header + 24, SAVE_HASH_BYTES, bytes + (bundle ? 4*ZENKAI_RECORD_COUNT : 0), save->records[0].size);
    envelope_checksum(header + 56, header, bytes, (size_t)length);
    if (snprintf(temporary, sizeof(temporary), "%s.part", path) >= (int)sizeof(temporary)) goto done;
    disk = fopen(temporary, "wb");
    if (!disk) goto done;
    ok = fwrite(header, 1, HEADER_V3, disk) == HEADER_V3 &&
         fwrite(bytes, 1, (size_t)length, disk) == (size_t)length;
    if (fclose(disk)) ok = 0;
    disk = NULL;
#ifdef _WIN32
    if (ok) ok = MoveFileExA(temporary, path, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH) != 0;
#else
    if (ok) ok = rename(temporary, path) == 0;
#endif
    if (!ok) remove(temporary);
    if (ok) {
        memcpy(save->id, header + 8, SAVE_ID_BYTES);
        save->hasId = 1;
    }
done:
    if (bytes) { crypto_wipe(bytes, (size_t)length); free(bytes); }
    if (disk) fclose(disk);
    return ok;
}

/* Import valid old companions, then retire them only after the consolidated
 * save has reached disk. Embedded records take precedence on a retry. */
static void migrate_records(const char *path, SaveContents *save) {
    static const char *const names[] = {"options", "teams", "fighters", "ultimate-teams",
        "ultimate-fighters", "online-fighters", "tournament-fighters"};
    char legacy[640];
    int i, changed = 0, retire[ZENKAI_RECORD_COUNT] = {0};
    for (i = 1; i < ZENKAI_RECORD_COUNT; i++) {
        SaveContents old = {0};
        if (snprintf(legacy, sizeof(legacy), "%s.%s", path, names[i-1]) >= (int)sizeof(legacy)) continue;
        if (load_envelope(legacy, &old) == 1 && old.records[0].size) {
            if (!save->records[i].size) {
                save->records[i] = old.records[0];
                old.records[0] = (SaveRecord){0};
                changed = 1;
            }
            retire[i] = 1;
        }
        contents_free(&old);
    }
    if (changed && !write_envelope(path, save, 0)) return;
    for (i = 1; i < ZENKAI_RECORD_COUNT; i++) if (retire[i]) {
        snprintf(legacy, sizeof(legacy), "%s.%s", path, names[i-1]);
        remove(legacy);
    }
}

static int load_main(const char *path, SaveContents *save) {
    int result = load_envelope(path, save);
    if (result >= 0) migrate_records(path, save);
    return result;
}

static FILE *record_stream(const SaveRecord *record) {
    FILE *file = Port_PackTempFile();
    if (file && ((record->size && fwrite(record->data, 1, record->size, file) != record->size) ||
                 fseek(file, 0, SEEK_SET))) {
        fclose(file);
        file = NULL;
    }
    return file;
}

FILE *Port_ZenkaiOpen(const char *path, int mode) {
    SaveContents save = {0};
    FILE *plain = NULL;
    pthread_mutex_lock(&sSaveLock);
    if (main_save(path)) load_main(path, &save);
    else load_envelope(path, &save);
    if (save.records[0].size || (mode & 0x200)) plain = record_stream(&save.records[0]);
    contents_free(&save);
    pthread_mutex_unlock(&sSaveLock);
    return plain;
}

int Port_ZenkaiGameExists(const char *path) {
    SaveContents save = {0};
    int result;
    pthread_mutex_lock(&sSaveLock);
    result = load_envelope(path, &save);
    result = result < 0 || save.records[0].size != 0;
    contents_free(&save);
    pthread_mutex_unlock(&sSaveLock);
    return result;
}

int Port_ZenkaiMetadata(const char *path, char save_id[33], char save_hash[65]) {
    SaveContents save = {0};
    uint8_t hash[SAVE_HASH_BYTES];
    int ok;
    if (save_id) save_id[0] = 0;
    if (save_hash) save_hash[0] = 0;
    if (!save_id || !save_hash || !main_save(path)) return 0;
    pthread_mutex_lock(&sSaveLock);
    ok = load_envelope(path, &save) == 1 && save.records[0].size;
    if (ok) {
        crypto_blake2b(hash, sizeof(hash), save.records[0].data, save.records[0].size);
        to_hex(save_id, save.id, sizeof(save.id));
        to_hex(save_hash, hash, sizeof(hash));
    }
    contents_free(&save);
    pthread_mutex_unlock(&sSaveLock);
    return ok;
}

int Port_ZenkaiFlush(const char *path, FILE *plain) {
    SaveContents save = {0};
    long pos = ftell(plain), length;
    int ok = 0, isMain = main_save(path);
    uint8_t *bytes = NULL;
    if (fflush(plain) || fseek(plain, 0, SEEK_END) || (length = ftell(plain)) < 0 || length > ZENKAI_MAX_SAVE) goto done;
    rewind(plain);
    bytes = malloc((size_t)length + 1);
    if (!bytes || fread(bytes, 1, (size_t)length, plain) != (size_t)length) goto done;
    pthread_mutex_lock(&sSaveLock);
    if (isMain) load_main(path, &save);
    else load_envelope(path, &save);
    free(save.records[0].data);
    save.records[0] = (SaveRecord){bytes, (size_t)length};
    bytes = NULL;
    ok = write_envelope(path, &save, isMain && sNewSavePending);
    if (ok && isMain) sNewSavePending = 0;
    contents_free(&save);
    pthread_mutex_unlock(&sSaveLock);
done:
    free(bytes);
    if (pos >= 0) fseek(plain, pos, SEEK_SET);
    return ok;
}

int Port_ZenkaiRecordOpen(const char *path, int record, FILE **plain) {
    SaveContents save = {0};
    int result;
    if (!plain) return -1;
    *plain = NULL;
    if (!main_save(path) || record <= 0 || record >= ZENKAI_RECORD_COUNT) return -1;
    pthread_mutex_lock(&sSaveLock);
    result = load_main(path, &save);
    if (result >= 0) {
        if (save.records[record].size) {
            *plain = record_stream(&save.records[record]);
            result = *plain ? 1 : -1;
        } else result = 0;
    }
    contents_free(&save);
    pthread_mutex_unlock(&sSaveLock);
    return result;
}

int Port_ZenkaiRecordWrite(const char *path, int record, const void *data, size_t size) {
    SaveContents save = {0};
    int ok = 0;
    if (!main_save(path) || record <= 0 || record >= ZENKAI_RECORD_COUNT || !data || !size || size > ZENKAI_MAX_SAVE) return 0;
    pthread_mutex_lock(&sSaveLock);
    if (load_main(path, &save) >= 0) {
        uint8_t *bytes = malloc(size);
        if (bytes) {
            memcpy(bytes, data, size);
            free(save.records[record].data);
            save.records[record] = (SaveRecord){bytes, size};
            ok = write_envelope(path, &save, 0);
        }
    }
    contents_free(&save);
    pthread_mutex_unlock(&sSaveLock);
    return ok;
}
