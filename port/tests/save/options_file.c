/* cc -std=gnu11 -fsanitize=address,undefined port/tests/save/options_file.c
 * port/src/plat_zenkai.c port/src/zenkai_crypto.c -o /tmp/options-file && /tmp/options-file */
#include "../../src/plat_mc.c"
#include "../../../include/menu/port_options_save.h"
#include <assert.h>

void Port_StateTouch(void *p,unsigned long n) { (void)p;(void)n; }
int Port_Setting(const char *name,int fallback) { (void)name;return fallback; }
int main(void) {
    char dir[]="/tmp/zenkai-options-file-XXXXXX";
    unsigned char save[0x4000]={0},payload[PORT_OPTIONS_FILE_BYTES],readback[PORT_OPTIONS_FILE_BYTES];
    int values[PORT_OPTION_SETTING_COUNT],decoded[PORT_OPTION_SETTING_COUNT];
    FILE *file;int bindings[PORT_PC_BINDINGS]={0},restored[PORT_PC_BINDINGS];
    int gamepad[PORT_GAMEPAD_BINDINGS]={109,10,4,3,111,11,2,1,102,103,100,101,104,105,5,PORT_GAMEPAD_CHORD|8|(9<<8),9},padRestored[PORT_GAMEPAD_BINDINGS];
    bindings[3]=13;bindings[PORT_PC_STORAGE_ACTIONS+1]=1;
    assert(mkdtemp(dir) && !chdir(dir));unsetenv("ZENKAIPOWER_SAVES");
    for(int i=0;i<PORT_OPTION_SETTING_COUNT;i++) values[i]=Port_OptionsDescriptor(i)->defaultValue;
    values[PORT_FPS_OPTION_ROW]=1;
    { unsigned char legacy[PORT_OPTIONS_SAVE_BYTES];
      Port_OptionsPayloadEncode(legacy,values);
      assert(Port_OptionsPayloadDecode(legacy,decoded) && decoded[PORT_FPS_OPTION_ROW]==1);
      legacy[3]='2';legacy[5]=0;
      assert(Port_OptionsPayloadDecode(legacy,decoded) && decoded[PORT_FPS_OPTION_ROW]==0);
    }
    values[0]=3;values[1]=3556;save[0x16A8]=7;save[0x1608]=0x86;
    Port_OptionsFileEncode(payload,save,values);Port_OptionsFileEncodeBindings(payload,bindings);
    Port_OptionsFileEncodeGamepad(payload,gamepad);
    int pc2[PORT_PC_BINDINGS]={0},pad2[PORT_GAMEPAD_BINDINGS]={0},pc2out[PORT_PC_BINDINGS],pad2out[PORT_GAMEPAD_BINDINGS];
    pc2[3]=14;pad2[3]=2;
    Port_OptionsFileEncodePlayer2(payload,pc2,pad2);
    assert(!Port_OptionsFileGamepadSlots(payload));
    Port_OptionsFileSetGamepadSlots(payload,0x12);
    assert(!Port_OptionsFileWrite(payload)); /* Original mode never writes the companion. */
    unsigned char team[]={1,2,3,4}, teamRead[sizeof(team)];
    assert(!Port_FighterMemoryWrite(0,team,sizeof(team)));
    Port_ZenkaiSelect();Port_ZenkaiCommit();Port_ZenkaiFinish();
    assert(Port_ZenkaiEnabled() && Port_OptionsFileRead(readback)==0);
    assert(!Port_FighterMemoryRead(0,teamRead,sizeof(teamRead)));
    /* Import both legacy files on the first record access, before a game save exists. */
    assert(!mkdir("savegame",0700));
    file=tmpfile();assert(file);
    assert(fwrite(team,1,sizeof(team),file)==sizeof(team) &&
           Port_ZenkaiFlush("savegame/zenkaipower.sav.teams",file));fclose(file);
    file=tmpfile();assert(file);
    assert(fwrite(payload,1,sizeof(payload),file)==sizeof(payload) &&
           Port_ZenkaiFlush("savegame/zenkaipower.sav.options",file));fclose(file);
    assert(Port_OptionsFileRead(readback)==1 && !memcmp(payload,readback,sizeof(payload)));
    assert(access("savegame/zenkaipower.sav.teams",F_OK)!=0);
    assert(access("savegame/zenkaipower.sav.options",F_OK)!=0);
    assert(!Port_FighterMemoryRead(0,teamRead,sizeof(teamRead)-1));
    assert(Port_FighterMemoryRead(0,teamRead,sizeof(teamRead)) && !memcmp(teamRead,team,sizeof(team)));
    unsigned char solo[]={8,9,10,11};
    assert(Port_FighterMemoryWrite(1,solo,sizeof(solo)));
    assert(Port_FighterMemoryRead(1,teamRead,sizeof(teamRead)) && !memcmp(teamRead,solo,sizeof(solo)));
    assert(Port_FighterMemoryRead(0,teamRead,sizeof(teamRead)) && !memcmp(teamRead,team,sizeof(team)));
    Port_OptionsFileSetTeamMemory(payload,1);
    assert(Port_OptionsFileWrite(payload));
    assert(access("savegame/zenkaipower.sav",F_OK)==0);
    assert(!Port_ZenkaiGameExists("savegame/zenkaipower.sav"));
    assert(!Port_ZenkaiOpen("savegame/zenkaipower.sav",1));
    assert(Port_OptionsFileRead(readback)==1 && !memcmp(payload,readback,sizeof(payload)));
    assert(Port_OptionsFileDecode(readback,decoded) && !memcmp(values,decoded,sizeof(values)));
    assert(Port_OptionsFileDecodeBindings(readback,restored) && !memcmp(bindings,restored,sizeof(bindings)));
    assert(Port_OptionsFileDecodeGamepad(readback,padRestored) && !memcmp(gamepad,padRestored,sizeof(gamepad)));
    assert(Port_OptionsFileGamepadSlots(readback)==0x12 && Port_OptionsFileTeamMemory(readback));
    assert(Port_OptionsFileDecodePlayer2(readback,pc2out,pad2out));
    assert(!memcmp(pc2,pc2out,sizeof(pc2)) && !memcmp(pad2,pad2out,sizeof(pad2)));
    /* The exact v8 length still reads, retaining 1P bindings and metadata. */
    payload[4]=8;
    assert(Port_ZenkaiRecordWrite("savegame/zenkaipower.sav",ZENKAI_RECORD_OPTIONS,payload,PORT_OPTIONS_FILE_V8_BYTES));
    assert(Port_OptionsFileRead(readback)==1 && !Port_OptionsFileDecodePlayer2(readback,pc2out,pad2out));
    assert(Port_OptionsFileDecodeBindings(readback,restored) && !memcmp(bindings,restored,sizeof(bindings)));
    payload[4]=9;
    bindings[PORT_PC_STORAGE_ACTIONS+1]=6;Port_OptionsFileEncodeBindings(payload,bindings);
    assert(Port_OptionsFileWrite(payload) && Port_OptionsFileRead(readback)==1);
    assert(Port_OptionsFileDecodeBindings(readback,restored) && restored[PORT_PC_STORAGE_ACTIONS+1]==6);
    bindings[PORT_PC_STORAGE_ACTIONS+1]=1;Port_OptionsFileEncodeBindings(payload,bindings);
    /* The previous companion format loads without inventing bindings. */
    payload[4]=1;
    assert(Port_ZenkaiRecordWrite("savegame/zenkaipower.sav",ZENKAI_RECORD_OPTIONS,payload,PORT_OPTIONS_FILE_V1_BYTES));
    assert(Port_OptionsFileRead(readback)==1 && !Port_OptionsFileDecodeBindings(readback,restored));
    /* Version 2: drop vertical camera/Pause and migrate dual bindings. */
    { int old[PORT_PC_BINDINGS]={0};
      old[12]=22;old[13]=23;old[14]=24;old[15]=25;old[16]=26;old[17]=27;old[18]=28;old[19]=29;
      old[3]=13;old[PORT_PC_STORAGE_ACTIONS+3]=1;
      payload[4]=2;Port_OptionsFileEncodeBindings(payload,old);
      assert(Port_OptionsFileDecodeBindings(payload,restored));
      assert(restored[12]==24 && restored[13]==25 && restored[14]==26 && restored[15]==27 && restored[16]==28);
      assert(!restored[3] && restored[PORT_PC_STORAGE_ACTIONS+3]==1 && !restored[17] && !restored[18] && !restored[19]);
      Port_OptionsFileEncodeBindings(payload,bindings);
    }
    payload[4]=3;
    assert(Port_ZenkaiRecordWrite("savegame/zenkaipower.sav",ZENKAI_RECORD_OPTIONS,payload,PORT_OPTIONS_FILE_V3_BYTES));
    assert(Port_OptionsFileRead(readback)==1 && !Port_OptionsFileDecodeGamepad(readback,padRestored));
    /* Reading the historical payload above is supported; new publications use
       the current envelope rather than an obsolete writer version. */
    Port_OptionsFileEncode(payload,save,values);
    Port_OptionsFileEncodeBindings(payload,bindings);
    Port_OptionsFileEncodeGamepad(payload,gamepad);
    assert(Port_OptionsFileWrite(payload));
    save[0x16A8]=1;save[0x1608]=0x40;save[0x168C]=99;save[100]=42;
    Port_OptionsFileApplyNative(readback,save);
    assert(save[0x16A8]==7 && save[0x1608]==0x46 && save[0x168C]==99 && save[100]==42);
    /* A game save must retain independently updated lineups and settings. */
    file=Port_ZenkaiOpen("savegame/zenkaipower.sav",0x202);assert(file);
    assert(fwrite(save,1,sizeof(save),file)==sizeof(save));
    assert(Port_ZenkaiFlush("savegame/zenkaipower.sav",file));fclose(file);
    assert(Port_ZenkaiGameExists("savegame/zenkaipower.sav"));
    char id[33],hash[65],nextId[33],nextHash[65];
    assert(Port_ZenkaiMetadata("savegame/zenkaipower.sav",id,hash));
    /* The game may have opened its write stream before a preference update. */
    file=Port_ZenkaiOpen("savegame/zenkaipower.sav",2);assert(file);
    solo[0]=19;
    assert(Port_FighterMemoryWrite(1,solo,sizeof(solo)));
    assert(Port_ZenkaiFlush("savegame/zenkaipower.sav",file));fclose(file);
    assert(Port_FighterMemoryRead(1,teamRead,sizeof(teamRead)) && !memcmp(teamRead,solo,sizeof(solo)));
    assert(Port_ZenkaiMetadata("savegame/zenkaipower.sav",nextId,nextHash));
    assert(!strcmp(id,nextId) && !strcmp(hash,nextHash));
    assert(Port_FighterMemoryRead(0,teamRead,sizeof(teamRead)) && !memcmp(teamRead,team,sizeof(team)));
    assert(Port_OptionsFileRead(readback)==1 && !memcmp(payload,readback,sizeof(payload)));
    file=Port_ZenkaiOpen("savegame/zenkaipower.sav",1);assert(file);
    unsigned char game[sizeof(save)];
    assert(fread(game,1,sizeof(game),file)==sizeof(game) && fgetc(file)==EOF && !memcmp(game,save,sizeof(game)));
    fclose(file);
    assert(access("savegame/zenkaipower.sav.fighters",F_OK)!=0);
    /* Failed publication leaves the last complete save intact. */
    assert(!mkdir("savegame/zenkaipower.sav.part",0700));
    assert(!Port_OptionsFileWrite(payload));
    assert(Port_OptionsFileRead(readback)==1 && !memcmp(payload,readback,sizeof(payload)));
    assert(!rmdir("savegame/zenkaipower.sav.part"));
    file=fopen("savegame/zenkaipower.sav","r+b");assert(file);
    assert(!fseek(file,50,SEEK_SET));int byte=fgetc(file);assert(byte!=EOF);
    assert(!fseek(file,50,SEEK_SET) && fputc(byte^1,file)!=EOF && !fclose(file));
    assert(Port_OptionsFileRead(readback)==-1); /* checksum fails */
    assert(!Port_OptionsFileWrite(payload)); /* Never overwrite corrupt gameplay to save settings. */
    payload[4]=255;assert(!Port_OptionsFileWrite(payload));
    setenv("ZENKAIPOWER_SAVES","session",1);
    assert(!Port_OptionsFileWrite(readback) && !Port_OptionsFileRead(readback));
    assert(!Port_FighterMemoryWrite(0,team,sizeof(team)) && !Port_FighterMemoryRead(0,teamRead,sizeof(teamRead)));
    unsetenv("ZENKAIPOWER_SAVES");
    /* Migrate a real gameplay envelope without changing its identity or data.
       A failed atomic replacement must leave the legacy file available. */
    assert(!mkdir("savegame/migration",0700));
    const char *migration="savegame/migration/zenkaipower.sav";
    const char *legacy="savegame/migration/zenkaipower.sav.fighters";
    file=Port_ZenkaiOpen(migration,0x202);assert(file);
    assert(fwrite(game,1,sizeof(game),file)==sizeof(game) && Port_ZenkaiFlush(migration,file));fclose(file);
    assert(Port_ZenkaiMetadata(migration,id,hash));
    file=tmpfile();assert(file);
    assert(fwrite(solo,1,sizeof(solo),file)==sizeof(solo) && Port_ZenkaiFlush(legacy,file));fclose(file);
    assert(!mkdir("savegame/migration/zenkaipower.sav.part",0700));
    assert(Port_ZenkaiRecordOpen(migration,ZENKAI_RECORD_FIGHTERS+1,&file)==1);
    fclose(file);
    assert(access(legacy,F_OK)==0);
    assert(!rmdir("savegame/migration/zenkaipower.sav.part"));
    assert(Port_ZenkaiRecordOpen(migration,ZENKAI_RECORD_FIGHTERS+1,&file)==1);
    assert(fread(teamRead,1,sizeof(teamRead),file)==sizeof(teamRead) && !memcmp(teamRead,solo,sizeof(solo)));
    fclose(file);
    assert(access(legacy,F_OK)!=0);
    assert(Port_ZenkaiMetadata(migration,nextId,nextHash));
    assert(!strcmp(id,nextId) && !strcmp(hash,nextHash));
    puts("Combined ZENKAI save, Options, fighter memory and migration checks passed");
    return 0;
}
