#ifndef ZENKAI_CRYPTO_H
#define ZENKAI_CRYPTO_H
#include <stdio.h>
/* v3 gameplay-only and v4 combined binary saves use checksums and atomic
 * replacement. Legacy encrypted v2 saves remain readable. Game handles expose
 * only the native gameplay bytes through an anonymous temporary stream. */
FILE *Port_ZenkaiOpen(const char *path, int mode);
int Port_ZenkaiFlush(const char *path, FILE *plain);
/* Named records in the main save. Record zero is reserved for gameplay. */
enum { ZENKAI_RECORD_OPTIONS = 1, ZENKAI_RECORD_FIGHTERS = 2, ZENKAI_RECORD_COUNT = 8 };
/* 1 = present, 0 = absent, -1 = invalid or unreadable save. */
int Port_ZenkaiRecordOpen(const char *path, int record, FILE **plain);
int Port_ZenkaiRecordWrite(const char *path, int record, const void *data, size_t size);
/* A settings-only save is not a populated emulated memory card. */
int Port_ZenkaiGameExists(const char *path);
/* Returns 1 for a validated main ZENKAI save containing gameplay. Outputs are
 * lowercase hex, NUL terminated (32 chars for the ID, 64 for the digest).
 * Missing, corrupt and unsupported-version files return 0 with empty outputs. */
int Port_ZenkaiMetadata(const char *path, char save_id[33], char save_hash[65]);
/* Save_SetDefaults begins a new logical game; opening an existing main save for read
 * cancels it. Neither action changes an on-disk file before a successful flush. */
void Port_ZenkaiNewGame(void);
void Port_ZenkaiExistingSaveLoaded(void);
#endif
