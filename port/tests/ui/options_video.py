#!/usr/bin/env python3
"""Native Video navigation and its real host apply/save bridge, without a game build."""
from pathlib import Path
import subprocess
import tempfile
root=Path(__file__).resolve().parents[3]
header=(root/'include/menu/port_options_page.h').read_text()
a=header.index('static s32 Option_PortInput(')
b=header.index('/* Wrap by measured glyph width',a)
top=header[header.index('static s32 Option_PortSettingCount('):header.index('extern void Port_FlashOptionsPlate(')]
ui=(root/'port/src/gs/ui.cpp').read_text()
c=ui.index('static SDL_SpinLock sNativeVideoLock;')
d=ui.index('static void video_tab(',c)
source=r'''
#include <assert.h>
#include <time.h>
#include "port_async_save.h"
#define PORT_HOST
#include <string.h>
#include <map>
#include <string>
#include "menu/port_video_options.h"
#include "menu/port_options_save.h"
extern "C" int Port_ZenkaiEnabled(void);
typedef int s32;typedef float f32;
struct PortMenuMouse { float x,y;int moved,confirm,cancel,wheel; };
int Port_PageAspectMilli(void) { return 1778; }
int Port_TitleMainChars43(void) { return 1; }
int Port_Menus43(void) { return 0; }
static int hover;
void PortMenuMouse_SetHover(int value) { hover=value; }
static int footerHit;
int Port_FlashMenuMouseHit(int scope,const char *name,float w,float h,float pivot,float x,float y) { return footerHit; }
#define PADG_UP 8
#define PADG_DOWN 4
#define PADG_LEFT 1
#define PADG_RIGHT 2
#define PADG_CROSS 0x200
#define PADG_TRIANGLE 0x400
#define OPT_ST_TOP 0
#define OPT_ITEM_CTRL 4
#define OPT_ITEM_SCREEN 2
#define OPT_ITEM_TYPE 7
#define OPT_ITEM_SCR2 8
#define OPT_ITEM_SCR_RESET 10
static int sOptionPcGamepad,sOptionPcPlayer,sOptionPcPlayerMenu;
static int Option_PcInput(void) { return 0; }
static int Option_PcFooter(void) { return 0; }
static int pcBindings[PORT_PC_BINDINGS];
static int player2Pc[PORT_PC_BINDINGS],player2Pad[PORT_GAMEPAD_BINDINGS],physicalSlots=0x21;
extern "C" int PortInput_GamepadSlotsGet(void) {return physicalSlots;}
extern "C" void PortInput_GamepadSlotsSet(int value) {physicalSlots=value ? value:0x21;}
extern "C" void PortInput_PlayerDefaults(int player,int gamepad) { if(gamepad) memset(player2Pad,0,sizeof(player2Pad));else memset(player2Pc,0,sizeof(player2Pc)); }
extern "C" void PortInput_PlayerGet(int player,int *pc,int *pad) { memcpy(pc,player2Pc,sizeof(player2Pc));memcpy(pad,player2Pad,sizeof(player2Pad)); }
extern "C" void PortInput_PlayerSet(int player,const int *pc,const int *pad) { memcpy(player2Pc,pc,sizeof(player2Pc));memcpy(player2Pad,pad,sizeof(player2Pad)); }
extern "C" void PortInput_PcGet(int *out) { memcpy(out,pcBindings,sizeof(pcBindings)); }
static int gamepadBindings[PORT_GAMEPAD_BINDINGS];
extern "C" void PortInput_GamepadGet(int *out) { memcpy(out,gamepadBindings,sizeof(gamepadBindings)); }
extern "C" void PortInput_GamepadSet(const int *in) { memcpy(gamepadBindings,in,sizeof(gamepadBindings)); }
extern "C" void PortInput_PcSet(const int *in) { memcpy(pcBindings,in,sizeof(pcBindings)); }
#define OPT_CLIP_BOTTOM 3
#define OPT_CLIP_ROW 0
#define OPT_CLIP_PICK 4
typedef int SDL_SpinLock;
void SDL_LockSpinlock(int *) {}
void SDL_UnlockSpinlock(int *) {}
static int sMeter=1,gsInterp,settingsWrites,apiSetting;
extern "C" int Port_ClashSquare(void) { return 0; }
extern "C" void Port_ClashSquareApply(int) {}
extern "C" int Port_VirtualGamepad(void) { return 0; }
extern "C" void Port_VirtualGamepadApply(int) {}
static int controllerStyle;
static int rememberTeams, teamWrites;
int Port_TeamMemoryEnabled(void) { return rememberTeams; }
void Port_TeamMemoryApply(int enabled) { rememberTeams=enabled; }
void Port_TeamMemoryPersist(void) { teamWrites++; }
void Port_SoloMemoryPersist(void) {}
void Port_UbTeamMemoryPersist(void) {}
void Port_UbSoloMemoryPersist(void) {}
void Port_TournamentMemoryPersist(void) {}
extern "C" int Port_ControllerStyle(void) { return controllerStyle; }
extern "C" void Port_ControllerStyleApply(int style) { controllerStyle=style; }

bool meter_on(void) { return sMeter!=0; }
static std::map<std::string,int> prefs;
static int japaneseAvailable=1,wiiAvailable=1;
int MenuTranslation_EuropeanAvailable(void) { return 1; }
void Port_SettingText(const char *,const char *fallback,char *out,int size) { if(size>0) { strncpy(out,fallback,size-1);out[size-1]=0; } }

int PortSongs_SoundtrackAvailable(void) { return japaneseAvailable; }
extern "C" int Port_WiiArtAvailable(void) { return wiiAvailable; }
int Port_Setting(const char *key,int fallback) { return !strcmp(key,"gpu_api") ? apiSetting:prefs.count(key) ? prefs[key]:fallback; }
void Port_SettingSave(const char *key,int value) { if(!strcmp(key,"gpu_api")) apiSetting=value;else prefs[key]=value; }
void Port_SettingsWrite(void) { settingsWrites++; }
struct PortVideo { int scale,aspectMilli,other,smooth2d,fullscreen,vsync,frameSkip,fxOff,sharpBlur; } video;
static int applied;
void GsGpu_GetSettings(PortVideo *v) { *v=video; }
void GsGpu_SetSettings(const PortVideo *v) { video=*v;applied++; }
static unsigned char optionsDisk[PORT_OPTIONS_FILE_BYTES];
static int optionsFileState,optionsWriteOk=1,optionsWrites,cacheCommits;
static pthread_mutex_t commitGate=PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t commitCondition=PTHREAD_COND_INITIALIZER;
static int blockCommit,commitStarted,releaseCommit;
extern "C" void Port_SettingsGameCommit(void) {cacheCommits++;}
extern "C" int Port_NetActive(void) {return 0;}
extern "C" int Port_OptionsFileRead(void *payload) {
    if(optionsFileState==1) memcpy(payload,optionsDisk,sizeof(optionsDisk));
    return optionsFileState;
}
extern "C" int Port_OptionsFileWrite(const void *payload) {
    pthread_mutex_lock(&commitGate);
    if(blockCommit) {
        commitStarted=1;pthread_cond_broadcast(&commitCondition);
        while(!releaseCommit) pthread_cond_wait(&commitCondition,&commitGate);
    }
    pthread_mutex_unlock(&commitGate);
    if(!optionsWriteOk) return 0;
    memcpy(optionsDisk,payload,sizeof(optionsDisk));optionsFileState=1;optionsWrites++;return 1;
}
'''+ui[c:d]+r'''
struct { int gamePressed,gameRepeat; } gPad[1];
struct { int state,cursor,voiceLine,greeted,resetStep,value,picker,dirty,mcBusy,page,fromPage;void *flash; } option,*gOption=&option;
static int sOptionVideoOriginal,sOptionVideoEditing,sOptionVideoRow,sOptionVideoFirst,sOptionVideoPhase,sOptionVideoClosing,sOptionFooterSelected,sOptionPickerClosing,plates=1,msg=1,zenkai=1;
static unsigned char gameSave[0x4000];
static void *gSaveData=gameSave;
static int saveFlow=-1;
void McFlow_Start(int mode) { saveFlow=mode; }
static int pageChanges;
void Flash_GotoLabel(void *,const char *label,int restart) { pageChanges++; }
extern "C" int Port_ZenkaiEnabled(void) { return zenkai; }
int MenuTranslation_PortTextCopy(const char *id,const char *fallback,char *out,int capacity) {
  (void)id;if(capacity<1)return 0;strncpy(out,fallback,capacity-1);out[capacity-1]=0;return 1;
}
static int sOptionFromPage,sOptionTopFirst,sOptionSettingsCategory,sOptionReturningTop;
static float sOptionTopScroll;
static const int sOptionTopOrder[]={1,2,3,4,PORT_OPTION_GENERAL,5};
void Option_PortPlates(int visible) { plates=visible; }
static int msgOpens;
void MsgWin_Open(void) { msg=1;msgOpens++; }
void MsgWin_Close(void) { msg=0; }
static int lastSound=-1,soundCount;
void Snd_PlaySe(int a,int b) { lastSound=b;soundCount++; }
static const char *footerLabel="";
static int nativeFooter;
struct MFlashRef {};
struct MFlashUv { int x0,y0,x1,y1; };
static int exitCaptionUpdates;
void Option_SetBottomText(void *,MFlashRef *,const char *name,MFlashUv uv) {
    assert(!strcmp(name,"mc_bottom_plate_1") || !strcmp(name,"mc_bottom_plate_2"));
    assert(uv.x0==0 && uv.y0==0 && uv.x1==256 && uv.y1==32);
    exitCaptionUpdates++;
}
void Port_FlashOptionsVideoPicker(int row) {}
static int pickerHit;
int Port_SelectionMouseHit(PortMenuMouse *,int,const char *,int,int,int,int,int) { return pickerHit; }
void Port_FlashOptionsVideoFooter(int enabled) { nativeFooter=enabled; }
void Option_PlateGoto(int a,int b,const char *label) { if(b==OPT_CLIP_BOTTOM) footerLabel=label; }
static void Option_PortPrepareFooter(void);
static void Option_PortDefaults(void);
static int sOptionPackConfirm,packOn=1,packCanDisable=1;
int Port_ZenkaiPackEnabled(void) { return packOn; }
int Port_ZenkaiPackCanDisable(void) { return packCanDisable; }
int Port_ZenkaiPackDisable(void) { if(!packCanDisable) return 0;packCanDisable=0;packOn=0;return 1; }
'''+header[header.index('static int Option_PortAvailable('):header.index('static s32 sOptionVideoRow')]+r'''

static int resetAnswer;
void Option_UpdateReset(void) {
    if(resetAnswer>0) Option_PortDefaults();
    sOptionPackConfirm=0;
    option.state=PORT_OPTION_VIDEO_PAGE;
}
static int lastVoice,voiceCount;
#define OPT_VOICE(n) (voiceCount++,lastVoice=(n))
'''+header[header.index('enum { PORT_SCREEN_VIDEO'):header.index('static s32 sOptionTopFirst')]+top+r'''
void Ps_PageSet(void) {}
'''+header[header.index('enum { PORT_OPTION_CUSTOM_PICKER'):header.index('static s32 sOptionVideoEditing')]+header[header.index('static s32 Option_PortHit('):header.index('static void Option_PortPlates(')]+header[header.index('static void Option_PortVideoEnsure('):header.index('/* Return 1 when')]+header[a:b]+header[header.index('static const char *Option_PortHeading('):header.index('/* Use the original footer,')]+header[header.index('static void Option_PortPrepareFooter(void) {'):header.index('/* Same native blue/gold decoration')]+r'''
static void key(int repeat,int pressed) {
    gPad[0].gameRepeat=repeat;gPad[0].gamePressed=pressed;Option_PortInput();native_video_apply();
}
int main(void) {
    option.state=0;option.cursor=4;video.other=42;
    key(PADG_DOWN,0);assert(option.cursor==6);
    key(PADG_DOWN,0);assert(option.cursor==5);
    key(PADG_DOWN,0);assert(option.cursor==1);
    key(PADG_UP,0);assert(option.cursor==5);
    key(PADG_UP,0);assert(option.cursor==6);
    option.cursor=OPT_ITEM_SCREEN;
    key(0,PADG_CROSS);assert(option.state==OPT_ITEM_SCREEN && plates && msg && sOptionVideoPhase==-16 && pageChanges==1 && msgOpens==0);
    key(0,PADG_CROSS);assert(video.scale==0); /* opening animation blocks input */
    for(int i=0;i<15;i++) {
        Option_PortAdvance();assert(sOptionVideoPhase<0 && plates);
        key(PADG_RIGHT,PADG_CROSS);assert(video.scale==0);
    }
    Option_PortAdvance();assert(sOptionVideoPhase==0 && !plates);
    key(0,PADG_CROSS);assert(video.scale==0); /* submenu entry has not completed */
    for(int i=0;i<16;i++) Option_PortAdvance();
    Option_PortPrepareFooter();assert(nativeFooter==1 && Option_PortHeading()==NULL);
    { PortMenuMouse mouse={500,176,1,1,0,0};
      gPad[0].gamePressed=gPad[0].gameRepeat=0;
      Option_PortScreenMouse(&mouse);Option_PortInput(); }
    assert(option.state==PORT_OPTION_VIDEO_PAGE && sOptionVideoPhase==-16 && pageChanges==2);
    key(PADG_RIGHT,PADG_CROSS);assert(video.scale==0); /* transition blocks input */
    for(int i=0;i<32;i++) Option_PortAdvance();
    Option_PortPrepareFooter();assert(nativeFooter==1 && !strcmp(Option_PortHeading(),"Video Settings"));
    key(PADG_RIGHT,0);assert(video.scale==0 && !sOptionVideoEditing);
    key(0,PADG_CROSS);assert(video.scale==0 && video.other==42 && sOptionVideoEditing && Option_PortVideoFocus(0)==2);
    key(PADG_RIGHT,0);assert(video.scale==1);
    for(int i=0;i<7;i++) key(PADG_RIGHT,0);
    assert(video.scale==8);
    key(PADG_RIGHT,0);assert(video.scale==0);
    key(PADG_LEFT,0);assert(video.scale==8);
    key(0,PADG_TRIANGLE);assert(!sOptionVideoEditing && !sOptionVideoClosing && video.scale==0);
    key(PADG_LEFT,0);assert(video.scale==0);
    key(PADG_DOWN,0);assert(sOptionVideoRow==1);
    key(PADG_RIGHT,0);assert(video.aspectMilli==0);
    key(0,PADG_CROSS);assert(sOptionVideoEditing && video.aspectMilli==0);
    for(int i=1;i<sPortVideoOptions[1].count;i++) {
        key(PADG_RIGHT,0);assert(video.aspectMilli==sPortVideoRatios[i]);
    }
    key(PADG_RIGHT,0);assert(video.aspectMilli==0);
    key(0,PADG_CROSS);assert(!sOptionVideoEditing && Option_PortVideoFocus(1)==1);
    assert(applied>0 && video.other==42);
    for(int row=2;row<PORT_VIDEO_OPTION_COUNT;row++) {
        int old=Port_OptionsVideoGet(row);
        Port_OptionsVideoChange(row,1);native_video_apply();
        assert(Port_OptionsVideoGet(row)==(old+1)%sPortVideoOptions[row].count);
        assert(video.other==42);
    }
    assert(video.smooth2d==1 && video.fullscreen==1 && video.vsync==1 && sMeter==1 &&
           video.frameSkip==1 && apiSetting==1 && gsInterp==1);
    assert(settingsWrites>0);
    /* Every binary setting opens the native selector; selection is provisional. */
    for(int row=0;row<PORT_VIDEO_OPTION_COUNT;row++) if(sPortVideoOptions[row].count==2) {
        option.state=PORT_OPTION_VIDEO_PAGE;sOptionVideoRow=row;
        int old=Port_OptionsVideoGet(row);
        key(0,PADG_CROSS);assert(option.state==PORT_OPTION_VIDEO_PICKER && option.value==old && option.picker==PORT_OPTION_CUSTOM_PICKER && Option_PortVideoFocus(row)==2);
        key(PADG_LEFT,0);assert(option.value==1-old && Port_OptionsVideoGet(row)==old);
        key(0,PADG_TRIANGLE);assert(sOptionPickerClosing && option.state==PORT_OPTION_VIDEO_PAGE && Port_OptionsVideoGet(row)==old && Option_PortVideoFocus(row)==1);
        key(0,0);assert(option.state==PORT_OPTION_VIDEO_PAGE && Option_PortPickerCaption()==row);
        key(0,PADG_CROSS);
        { PortMenuMouse mouse={};mouse.moved=1;pickerHit=old ? 1:2;
          gPad[0].gamePressed=gPad[0].gameRepeat=0;
          Option_PortPickerMouse(&mouse);assert(option.value==1-old && Port_OptionsVideoGet(row)==old);
          mouse.confirm=1;Option_PortPickerMouse(&mouse);Option_PortInput();native_video_apply(); }
        assert(Port_OptionsVideoGet(row)==1-old && sOptionPickerClosing && option.state==PORT_OPTION_VIDEO_PAGE && Option_PortVideoFocus(row)==1);
        key(0,0);assert(option.state==PORT_OPTION_VIDEO_PAGE);
    }
    pickerHit=0;sOptionVideoFirst=0;sOptionVideoRow=0;
    /* Wheel scroll and native chevrons use the same four-row viewport. */
    { PortMenuMouse mouse={500,88,1,0,0,0};gPad[0].gamePressed=gPad[0].gameRepeat=0;
      Option_PortVideoMouse(&mouse);assert(sOptionVideoRow==0);
      mouse.wheel=1;Option_PortVideoMouse(&mouse);Option_PortInput();assert(sOptionVideoRow==1);
      mouse.wheel=0;mouse.confirm=1;mouse.x=512+(272-512)*(1333.333f/1778);mouse.y=252;
      gPad[0].gamePressed=gPad[0].gameRepeat=0;Option_PortVideoMouse(&mouse);Option_PortInput();
      assert(sOptionVideoRow==4 && sOptionVideoFirst==1);
      mouse.y=64;gPad[0].gamePressed=gPad[0].gameRepeat=0;
      Option_PortVideoMouse(&mouse);Option_PortInput();assert(sOptionVideoRow==0 && sOptionVideoFirst==0);
    }
    /* A first click anywhere on an inline row opens editing without changing
       it. Hidden arrows cannot adjust values; hover cannot steal active focus. */
    for(int row : {0,1,7}) {
        sOptionVideoRow=row;sOptionVideoFirst=row<4 ? 0:4;
        int old=Port_OptionsVideoGet(row),slot=row-sOptionVideoFirst;
        float narrow=1333.333f/1778;
        PortMenuMouse mouse={512+(360-512)*narrow,88+44.f*slot,1,1,0,0};
        gPad[0].gamePressed=gPad[0].gameRepeat=0;
        Option_PortVideoMouse(&mouse);Option_PortInput();native_video_apply();
        assert(sOptionVideoEditing && Option_PortVideoEditing(row) && !Option_PortVideoEditing((row+1)%8));
        assert(Port_OptionsVideoGet(row)==old);
        int first=sOptionVideoFirst;
        key(PADG_UP,0);key(PADG_DOWN,0);
        assert(sOptionVideoEditing && sOptionVideoRow==row && sOptionVideoFirst==first);
        gPad[0].gamePressed=gPad[0].gameRepeat=0;
        Option_PortVideoMouse(&mouse);Option_PortInput();native_video_apply();
        assert(Port_OptionsVideoGet(row)==(old+sPortVideoOptions[row].count-1)%sPortVideoOptions[row].count);
        mouse.x=512+(480-512)*narrow;
        gPad[0].gamePressed=gPad[0].gameRepeat=0;
        Option_PortVideoMouse(&mouse);Option_PortInput();native_video_apply();
        assert(sOptionVideoEditing && Port_OptionsVideoGet(row)==old);
        mouse.confirm=0;mouse.y=88+44.f*((slot+1)%4);
        gPad[0].gamePressed=gPad[0].gameRepeat=0;Option_PortVideoMouse(&mouse);
        assert(sOptionVideoRow==row && sOptionVideoEditing);
        mouse.confirm=1;gPad[0].gamePressed=gPad[0].gameRepeat=0;
        Option_PortVideoMouse(&mouse);Option_PortInput();
        assert(sOptionVideoRow==row && sOptionVideoEditing && sOptionVideoFirst==first);
        mouse.x=512+(272-512)*narrow;mouse.y=252;
        gPad[0].gamePressed=gPad[0].gameRepeat=0;
        Option_PortVideoMouse(&mouse);Option_PortInput();
        assert(sOptionVideoRow==row && sOptionVideoEditing && sOptionVideoFirst==first);
        footerHit=1;mouse.x=500;mouse.y=300;
        gPad[0].gamePressed=gPad[0].gameRepeat=0;
        Option_PortVideoMouse(&mouse);Option_PortInput();footerHit=0;
        assert(sOptionVideoRow==row && sOptionVideoEditing && option.state==PORT_OPTION_VIDEO_PAGE);
        key(PADG_RIGHT,0);assert(Port_OptionsVideoGet(row)==(old+1)%sPortVideoOptions[row].count);
        mouse.cancel=1;Option_PortVideoMouse(&mouse);Option_PortInput();native_video_apply();
        assert(Port_OptionsVideoGet(row)==old);
        assert(!sOptionVideoEditing && !sOptionVideoClosing && !Option_PortVideoEditing(row));
        key(PADG_RIGHT,0);assert(Port_OptionsVideoGet(row)==old);
        key(0,PADG_CROSS);key(PADG_LEFT,0);
        int confirmed=(old+sPortVideoOptions[row].count-1)%sPortVideoOptions[row].count;
        key(0,PADG_CROSS);assert(!sOptionVideoEditing && Port_OptionsVideoGet(row)==confirmed && lastSound==1);
        key(0,PADG_CROSS);key(PADG_RIGHT,0);key(0,PADG_TRIANGLE);
        assert(!sOptionVideoEditing && Port_OptionsVideoGet(row)==confirmed && lastSound==2);
    }
    sOptionVideoRow=1;sOptionVideoFirst=0;

    for(int i=1;i<sPortOptionCounts[0];i++) key(PADG_DOWN,0);
    assert(sOptionVideoRow==sPortOptionCounts[0]);Option_PortPrepareFooter();
    assert(nativeFooter && !strcmp(footerLabel,"fl_on_start"));
    key(0,PADG_CROSS);Option_PortPrepareFooter();
    assert(!strcmp(footerLabel,"fl_ok"));
    assert(option.state==PORT_OPTION_VIDEO_RESET && !sOptionVideoClosing);
    int unchanged=video.scale;resetAnswer=0;key(0,0);assert(video.scale==unchanged && option.state==23);
    Option_PortPrepareFooter();assert(!strcmp(footerLabel,"fl_on_start"));
    key(0,PADG_CROSS);resetAnswer=1;key(0,0);
    assert(video.scale==0 && video.aspectMilli==0 && video.other==42 && option.state==23);
    assert(video.smooth2d==1 && video.fullscreen==1 && video.vsync==0 && sMeter==1 &&
           video.frameSkip==0 && apiSetting==0 && gsInterp==0);
    int changesBeforeClose=pageChanges;key(0,PADG_TRIANGLE);
    assert(sOptionVideoClosing && pageChanges==changesBeforeClose+1);
    for(int i=0;i<16;i++) Option_PortAdvance();
    assert(option.state==OPT_ITEM_SCREEN && option.cursor==PORT_SCREEN_VIDEO && msg && msgOpens==0);
    assert(nativeFooter==1 && sOptionVideoPhase==0 && !sOptionVideoClosing);
    for(int i=0;i<16;i++) Option_PortAdvance();
    key(PADG_UP,0);assert(option.cursor==OPT_ITEM_SCR2);
    key(PADG_UP,0);assert(option.cursor==OPT_ITEM_TYPE);
    key(PADG_DOWN,0);assert(option.cursor==OPT_ITEM_SCR2);
    key(PADG_DOWN,0);assert(option.cursor==PORT_SCREEN_VIDEO);
    key(PADG_DOWN,0);assert(option.cursor==PORT_SCREEN_EFFECTS);
    key(PADG_DOWN,0);assert(option.cursor==OPT_ITEM_SCR_RESET && lastVoice==10 && option.voiceLine==10);
    key(PADG_DOWN,0);assert(option.cursor==OPT_ITEM_TYPE);
    { PortMenuMouse mouse={500,220,1,1,0,0};gPad[0].gamePressed=gPad[0].gameRepeat=0;
      Option_PortScreenMouse(&mouse);Option_PortInput(); }
    assert(option.state==PORT_OPTION_VIDEO_PAGE && sOptionSettingsCategory==1);
    for(int i=0;i<32;i++) Option_PortAdvance();
    assert(!strcmp(Option_PortHeading(),"Visual Effects"));
    video.scale=3;video.aspectMilli=1778;video.fxOff=128|2|16;video.sharpBlur=1;native_video_apply();
    for(int row=0;row<PORT_BATTLE_EFFECT_COUNT;row++) {
        sOptionVideoRow=row;Option_PortVideoEnsure();
        int old=Option_PortSettingGet(row),mask=video.fxOff,sharp=video.sharpBlur;
        key(0,PADG_CROSS);assert(option.state==PORT_OPTION_VIDEO_PICKER && option.picker==PORT_OPTION_CUSTOM_PICKER);
        key(PADG_RIGHT,0);key(0,PADG_TRIANGLE);key(0,0);
        assert(video.fxOff==mask && video.sharpBlur==sharp);
        key(0,PADG_CROSS);key(PADG_RIGHT,0);key(0,PADG_CROSS);
        assert(Option_PortSettingGet(row)==1-old);
        int bit=sPortBattleEffectBits[row];
        if(bit) assert(video.fxOff==(mask^bit) && video.sharpBlur==sharp);
        else assert(video.fxOff==mask && video.sharpBlur==1-sharp);
        assert((video.fxOff&128) && video.scale==3 && video.aspectMilli==1778 && video.other==42 && sMeter==1);
        key(0,0);
    }
    int effectMask=video.fxOff,effectSharp=video.sharpBlur;
    sOptionVideoRow=PORT_BATTLE_EFFECT_COUNT;key(0,PADG_CROSS);resetAnswer=0;key(0,0);
    assert(video.fxOff==effectMask && video.sharpBlur==effectSharp);
    key(0,PADG_CROSS);resetAnswer=1;key(0,0);
    assert(video.fxOff==128 && video.sharpBlur==1 && video.scale==3 && video.aspectMilli==1778 && sMeter==1);
    /* Video defaults must also leave all effect fields untouched. */
    video.fxOff=128|1|64;video.sharpBlur=0;native_video_apply();
    Port_OptionsVideoDefaults();native_video_apply();
    assert(video.fxOff==(128|1|64) && video.sharpBlur==0 && sMeter==1);
    key(0,PADG_TRIANGLE);for(int i=0;i<16;i++) Option_PortAdvance();
    assert(option.state==OPT_ITEM_SCREEN && option.cursor==PORT_SCREEN_EFFECTS);
    for(int i=0;i<16;i++) Option_PortAdvance();
    key(0,PADG_TRIANGLE);
    for(int i=0;i<16;i++) Option_PortAdvance();
    assert(option.state==OPT_ST_TOP && option.cursor==OPT_ITEM_SCREEN);
    sOptionSettingsCategory=0;
    video.aspectMilli=1777;native_video_apply();assert(Port_OptionsVideoGet(1)==2);
    /* Four visible rows; chevrons reveal General without moving EXIT. */
    {
        PortMenuMouse mouse={};
        option.state=0;option.cursor=1;sOptionTopFirst=0;sOptionTopScroll=0;
        mouse.moved=1;mouse.x=500;
        for(int i=0;i<4;i++) {
            mouse.y=72+i*44+16;assert(Option_PortTopMouse(&mouse)==i+1);
        }
        mouse.x=512+(272-512)*(1333.333f/1778);mouse.y=252;mouse.confirm=1;
        gPad[0].gamePressed=gPad[0].gameRepeat=0;
        assert(Option_PortTopMouse(&mouse)==-1 && (gPad[0].gameRepeat&PADG_DOWN));
        Option_PortInput();assert(sOptionTopFirst==1 && option.cursor==PORT_OPTION_GENERAL);
        sOptionTopScroll=0;gPad[0].gameRepeat=0;
        Option_PortTopMouse(&mouse);assert(!gPad[0].gameRepeat); /* no more entries below */
        mouse.confirm=0;mouse.x=500;mouse.y=220;assert(Option_PortTopMouse(&mouse)==PORT_OPTION_GENERAL);
        footerHit=1;mouse.y=300;assert(Option_PortTopMouse(&mouse)==5);footerHit=0;
        mouse.x=512+(272-512)*(1333.333f/1778);mouse.y=64;mouse.confirm=1;
        Option_PortTopMouse(&mouse);Option_PortInput();assert(sOptionTopFirst==0 && option.cursor==1);
    }
    /* EXIT and every category's Default play selection only on focus change. */
    { int state=option.state,row=sOptionVideoRow,category=sOptionSettingsCategory,phase=sOptionVideoPhase;
      PortMenuMouse mouse={500,300,1,0,0,0};footerHit=1;sOptionVideoPhase=16;sOptionVideoClosing=0;
      for(int page=-1;page<PORT_OPTION_CATEGORY_COUNT;page++) {
        option.state=page<0 ? OPT_ITEM_SCREEN:PORT_OPTION_VIDEO_PAGE;option.cursor=OPT_ITEM_TYPE;
        sOptionSettingsCategory=page<0 ? 0:page;sOptionVideoRow=0;
        auto hover=page<0 ? Option_PortScreenMouse:Option_PortVideoMouse;
        int sounds=soundCount,voices=voiceCount;hover(&mouse);
        assert(lastSound==0 && soundCount==sounds+1 && voiceCount==voices+1 && lastVoice==10);
        hover(&mouse);assert(soundCount==sounds+1 && voiceCount==voices+1);
      }
      footerHit=0;option.state=state;sOptionVideoRow=row;sOptionSettingsCategory=category;sOptionVideoPhase=phase;
    }
    /* General exposes all seven settings directly from Options. */
    option.state=OPT_ST_TOP;option.cursor=PORT_OPTION_GENERAL;
    wiiAvailable=0;native_video_apply();key(0,PADG_CROSS);
    for(int i=0;i<32;i++) Option_PortAdvance();
    assert(sOptionSettingsCategory==PORT_OPTION_GENERAL_CATEGORY && Option_PortSettingCount()==8);
    assert(!strcmp(Option_PortHeading(),"General"));
    const int generalOrder[]={19,21,PORT_TEAM_MEMORY_OPTION_ROW,20,18,17,16,PORT_CLASSIC_OPTION_ROW};
    for(int i=0;i<8;i++) assert(Option_PortSettingRow(i)==generalOrder[i]);
    assert(Option_PortDescriptor(2)->defaultValue==1);
    sOptionVideoRow=2;key(0,PADG_CROSS);key(PADG_RIGHT,0);assert(!rememberTeams && !teamWrites);
    key(0,PADG_TRIANGLE);key(0,0);assert(!rememberTeams && !teamWrites);
    key(0,PADG_CROSS);key(PADG_RIGHT,0);key(0,PADG_CROSS);key(0,0);
    assert(rememberTeams && teamWrites==1 && option.dirty);
    unsigned char teamOptionSave[0x4000]={0};
    Port_OptionsSaveSync(teamOptionSave);
    assert(Port_OptionsFileTeamMemory(sOptionsSnapshot));
    unsigned char preference[PORT_OPTIONS_FILE_BYTES];
    memcpy(preference,sOptionsSnapshot,sizeof(preference));
    Port_OptionsFileSetControllerStyle(preference,1);
    assert(Port_OptionsFileTeamMemory(preference));
    Port_OptionsFileSetTeamMemory(preference,0);
    assert(!Port_OptionsFileTeamMemory(preference) && Port_OptionsFileControllerStyle(preference));
    unsigned char legacyPreference[PORT_OPTIONS_FILE_BYTES]={0};
    assert(Port_OptionsFileTeamMemory(legacyPreference));
    sOptionVideoRow=8;key(0,PADG_CROSS);resetAnswer=1;key(0,0);
    assert(rememberTeams);
    Port_OptionsVideoChange(17,1);native_video_apply();assert(prefs["skip_intro"]==1);
    Port_OptionsCategoryDefaults(PORT_OPTION_GENERAL_CATEGORY);native_video_apply();assert(prefs["skip_intro"]==0);
    japaneseAvailable=0;native_video_apply();sOptionVideoRow=0;
    key(0,PADG_CROSS);assert(option.state==PORT_OPTION_VIDEO_PAGE);
    Port_OptionsVideoChange(19,1);native_video_apply();assert(prefs["game_version"]==0);
    japaneseAvailable=1;native_video_apply();Port_OptionsVideoChange(19,1);native_video_apply();assert(prefs["game_version"]==1);
    sOptionVideoRow=3;key(0,PADG_CROSS);assert(option.state==PORT_OPTION_VIDEO_PAGE);
    wiiAvailable=1;native_video_apply();prefs["dragon_net_mode"]=0;native_video_apply();assert(prefs["dragon_net_mode"]==1);
    sOptionVideoRow=7;assert(!strcmp(Option_PortDescriptor(7)->label,"Classic Mode"));
    assert(Option_PortSettingGet(7)==0 && Option_PortAvailable(PORT_CLASSIC_OPTION_ROW));
    key(0,PADG_CROSS);assert(option.state==PORT_OPTION_VIDEO_PICKER);
    key(PADG_LEFT,0);assert(option.value==1 && packOn);
    key(0,PADG_TRIANGLE);key(0,0);assert(packOn && !sOptionPackConfirm);
    key(0,PADG_CROSS);key(PADG_LEFT,0);key(0,PADG_CROSS);
    assert(sOptionPackConfirm && packOn && option.state==PORT_OPTION_VIDEO_PAGE);
    key(0,0);assert(option.state==PORT_OPTION_VIDEO_RESET && packOn);
    resetAnswer=-1;key(0,0);assert(packOn && !sOptionPackConfirm);
    key(0,PADG_CROSS);key(PADG_LEFT,0);key(0,PADG_CROSS);key(0,0);
    resetAnswer=1;key(0,0);assert(!packOn && !packCanDisable && option.dirty);
    assert(!Option_PortAvailable(PORT_CLASSIC_OPTION_ROW) && Option_PortSettingGet(6)==1);
    assert(Option_PortSettingCount()==8 && sOptionVideoRow==6 && Option_PortSettingRow(6)==PORT_CLASSIC_OPTION_ROW);
    const int classicOrder[]={19,21,20,18,17,16,PORT_CLASSIC_OPTION_ROW,PORT_TEAM_MEMORY_OPTION_ROW};
    for(int i=0;i<8;i++) assert(Option_PortSettingRow(i)==classicOrder[i]);
    key(PADG_DOWN,0);assert(sOptionVideoRow==7 && !Option_PortSettingGet(7));
    key(0,PADG_CROSS);assert(option.state==PORT_OPTION_VIDEO_PAGE && rememberTeams);
    key(0,PADG_CROSS);assert(option.state==PORT_OPTION_VIDEO_PAGE && !sOptionPackConfirm);
    Port_OptionsCategoryDefaults(PORT_OPTION_GENERAL_CATEGORY);native_video_apply();assert(!packOn);
    packOn=1;packCanDisable=0;
    assert(Option_PortSettingCount()==8 && Option_PortSettingGet(7)==0);
    sOptionVideoRow=6;key(PADG_DOWN,0);assert(sOptionVideoRow==7);
    key(0,PADG_CROSS);assert(option.state==PORT_OPTION_VIDEO_PAGE && packOn);
    key(PADG_DOWN,0);assert(sOptionVideoRow==8);
    key(PADG_DOWN,0);assert(sOptionVideoRow==0);
    key(0,PADG_TRIANGLE);for(int i=0;i<16;i++) Option_PortAdvance();
    assert(option.state==OPT_ST_TOP && option.cursor==PORT_OPTION_GENERAL);
    packCanDisable=1;option.dirty=0;
    /* All Options live in the companion; Sync leaves the main save intact. */
    unsigned char save[0x4000]={0},original[0x4000];
    memset(save,0xA5,sizeof(save));memcpy(original,save,sizeof(save));
    memset(sOptionsSnapshot,0,sizeof(sOptionsSnapshot));
    assert(!Port_OptionsSaveSync(save) && !memcmp(save,original,sizeof(save)));
    assert(optionsWrites==0 && Port_OptionsSaveCommit() && optionsWrites==1);
    int savedValues[PORT_OPTION_SETTING_COUNT];assert(Port_OptionsFileDecode(optionsDisk,savedValues));
    Port_OptionsVideoChange(0,1);assert(!Port_OptionsSaveSync(save));native_video_apply();assert(Port_OptionsSaveSync(save));
    assert(!Port_OptionsSaveSync(save) && optionsWrites==1); /* staging is not a disk write */
    optionsWriteOk=0;assert(!Port_OptionsSaveCommit() && optionsWrites==1);
    optionsWriteOk=1;assert(Port_OptionsSaveCommit());
    assert(Port_OptionsFileDecode(optionsDisk,savedValues));
    { /* Legacy embedded choices migrate only if no companion exists. */
      unsigned char legacySave[0x4000];int legacyValues[PORT_OPTION_SETTING_COUNT];
      memcpy(legacySave,save,sizeof(save));Port_OptionsSaveEncode(legacySave,savedValues);
      legacySave[PORT_OPTIONS_SAVE_OFFSET+3]='1';
      for(int row=16;row<=18;row++) legacySave[PORT_OPTIONS_SAVE_OFFSET+8+row*2]^=1;
      assert(Port_OptionsSaveDecode(legacySave,legacyValues));
      assert(!memcmp(savedValues,legacyValues,sizeof(savedValues)));
      optionsFileState=0;Port_OptionsSaveLoad(legacySave);native_video_apply();
      Port_OptionsSaveSync(legacySave);assert(!Port_OptionsSaveDecode(legacySave,legacyValues));
      assert(Port_OptionsSaveCommit());
    }
    Port_OptionsVideoChange(0,1);native_video_apply();
    Port_OptionsSaveLoad(save);native_video_apply();assert(video.scale==savedValues[0]);
    optionsFileState=-1; /* corrupt companion is ignored, with no legacy fallback */
    int scaleBefore=video.scale;Port_OptionsSaveLoad(save);native_video_apply();assert(video.scale==scaleBefore);
    optionsFileState=1;Port_OptionsSaveLoad(save);native_video_apply();
    assert(!Port_ControllerStyle());
    Port_ControllerStyleApply(1);
    assert(Port_OptionsSaveSync(save) && Port_OptionsSaveCommit());
    assert(Port_OptionsFileControllerStyle(optionsDisk));
    Port_ControllerStyleApply(0);
    Port_OptionsSaveLoad(save);native_video_apply();
    assert(Port_ControllerStyle());
    pcBindings[3]=0;pcBindings[PORT_PC_STORAGE_ACTIONS+3]=1;
    assert(Port_OptionsSaveSync(save) && Port_OptionsSaveCommit());
    memset(pcBindings,0,sizeof(pcBindings));Port_OptionsSaveLoad(save);native_video_apply();
    assert(pcBindings[3]==0 && pcBindings[PORT_PC_STORAGE_ACTIONS+3]==1);
    /* Native settings restore without replacing progress or unknown flag bits. */
    save[0x16A8]=7;assert(Port_OptionsSaveSync(save));assert(Port_OptionsSaveCommit());
    save[0x16A8]=2;save[0x1608]^=0x80;save[0x168C]=42;save[123]=99;
    Port_OptionsSaveLoad(save);native_video_apply();
    assert(save[0x16A8]==7 && save[0x1608]==(original[0x1608]^0x80) && save[0x168C]==42 && save[123]==99);
    /* Both Autosave policies keep changes dirty until the native Options exit. */
    assert(!Option_PortSaveChanges());
    int pageBefore=option.state;Port_OptionsVideoChange(0,1);
    assert(!Option_PortSaveChanges());native_video_apply();
    assert(!Option_PortSaveChanges() && saveFlow==-1 && option.dirty && !option.mcBusy);
    assert(option.state==pageBefore && !Option_PortSaveChanges());native_video_apply();
    option.mcBusy=0;option.dirty=0;saveFlow=-1;
    Port_OptionsVideoChange(21,1);native_video_apply();assert(prefs["save_quick"]==1);
    assert(!Option_PortSaveChanges() && option.dirty && !option.mcBusy && saveFlow==-1);
    Port_OptionsVideoChange(0,1);native_video_apply();
    assert(!Option_PortSaveChanges() && option.dirty && !option.mcBusy && saveFlow==-1);
    assert(option.state==pageBefore); /* returning through submenus does not prompt */
    Port_OptionsVideoChange(21,1);native_video_apply();assert(prefs["save_quick"]==0);
    assert(!Option_PortSaveChanges() && option.dirty && !option.mcBusy && saveFlow==-1);
    option.mcBusy=0;
    Port_OptionsSaveSync(save);int retained[PORT_OPTION_SETTING_COUNT];
    assert(Port_OptionsSaveCommit() && Port_OptionsFileDecode(optionsDisk,retained));
    wiiAvailable=0;native_video_apply();Port_OptionsSaveLoad(save);native_video_apply();
    assert(!Port_OptionsSaveSync(save)); /* missing Wii assets do not erase saved mode */
    zenkai=0;memcpy(save,original,sizeof(save));
    assert(!Port_OptionsSaveSync(save) && !memcmp(save,original,sizeof(save)));
    zenkai=0;option.state=0;option.cursor=4;
    gPad[0].gameRepeat=PADG_DOWN;gPad[0].gamePressed=0;
    assert(!Option_PortInput() && option.cursor==4 && Option_PortHeading()==NULL); /* Original heading. */
    option.cursor=6;assert(!Option_PortInput() && option.cursor==4);
    option.state=OPT_ITEM_SCREEN;option.cursor=OPT_ITEM_SCR2;
    assert(!Option_PortInput() && option.state==OPT_ITEM_SCREEN && option.cursor==OPT_ITEM_SCR2);
    option.state=PORT_OPTION_VIDEO_PAGE;option.cursor=6;plates=msg=0;
    int savedScale=video.scale;
    key(PADG_RIGHT,0);
    assert(option.state==0 && option.cursor==4 && plates && msg && video.scale==savedScale);
    zenkai=1;
    int before=video.scale;
    Port_OptionsVideoChange(0,1);assert(video.scale==before); /* queued, not applied on game thread */
    int queued=Port_OptionsVideoGet(0);native_video_apply();assert(video.scale==sPortVideoScales[queued]);
    assert(Port_OptionsCategoryRow(0,sPortOptionCounts[0]-1)==PORT_FPS_OPTION_ROW);
    assert(Port_OptionsCategoryRow(PORT_OPTION_GENERAL_CATEGORY,7)==PORT_CLASSIC_OPTION_ROW);
    Port_OptionsVideoChange(PORT_FPS_OPTION_ROW,1);native_video_apply();
    assert(Port_OptionsVideoGet(PORT_FPS_OPTION_ROW)==1);
    Port_OptionsVideoDefaults();native_video_apply();
    assert(Port_OptionsVideoGet(PORT_FPS_OPTION_ROW)==0);
    int count=applied;Port_OptionsVideoChange(PORT_OPTION_SETTING_COUNT,1);assert(applied==count);
    Port_OptionsSaveSync(save);blockCommit=1;
    int writesBefore=optionsWrites;
    assert(Port_OptionsSaveCommitAsync()==-1);
    pthread_mutex_lock(&commitGate);
    while(!commitStarted) pthread_cond_wait(&commitCondition,&commitGate);
    pthread_mutex_unlock(&commitGate);
    for(int frame=0;frame<120;frame++) assert(Port_OptionsSaveCommitAsync()==-1 && cacheCommits==0);
    memset(sOptionsSnapshot,0,sizeof(sOptionsSnapshot)); /* worker owns a separate snapshot */
    pthread_mutex_lock(&commitGate);releaseCommit=1;pthread_cond_broadcast(&commitCondition);pthread_mutex_unlock(&commitGate);
    struct timespec pause={0,1000000};int commitStatus=-1;
    for(int i=0;i<5000 && commitStatus<0;i++) {commitStatus=Port_OptionsSaveCommitAsync();if(commitStatus<0)nanosleep(&pause,NULL);}
    assert(commitStatus==1 && cacheCommits==1 && optionsWrites==writesBefore+1);
    int committed[PORT_OPTION_SETTING_COUNT];assert(Port_OptionsFileDecode(optionsDisk,committed));
    Port_OptionsSaveSync(save);optionsWriteOk=0;blockCommit=0;
    assert(Port_OptionsSaveCommitAsync()==-1);commitStatus=-1;
    for(int i=0;i<5000 && commitStatus<0;i++) {commitStatus=Port_OptionsSaveCommitAsync();if(commitStatus<0)nanosleep(&pause,NULL);}
    assert(commitStatus==0 && cacheCommits==1); /* failed companion never publishes settings */

    return 0;
}
'''
with tempfile.TemporaryDirectory() as tmp:
    src=Path(tmp)/'video.cpp';src.write_text(source);exe=Path(tmp)/'video'
    subprocess.run(['c++','-std=c++17','-fsanitize=undefined','-I'+str(root/'include'),'-I'+str(root/'port/src'),'-pthread',str(src),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
print('Native Video navigation and settings bridge checks passed')
