#!/usr/bin/env python3
"""Check production team setup preserves Training rules and all selected members."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
text = (root / 'src/menu/menu_e_b.c').read_text()
start = text.index('        cpuLevel = CpuLevel_FromSetting', text.index('s32 TeamSel_Run('))
end = text.index('        BattleSetup_Finish();', start) + len('        BattleSetup_Finish();')
memory_start = text.index('typedef struct TeamMemory {')
memory_end = text.index('\n#endif', memory_start)
solo = (root / 'src/menu/menu_c_e.c').read_text()
solo_start = solo.index('typedef struct SoloMemory')
solo_end = solo.index('\n#endif', solo_start)
loader = (root / 'src/battle/battle_load.c').read_text()
fix_start = loader.index('void BattleSetup_FixForMode(void) {')
fix_end = loader.index('\n/* Sets a side', fix_start)
source = r'''
#include <assert.h>
#include "common.h"
#include "menu/menu_f.h"
#include "menu/menu_d.h"
#include "menu/port_fighter_memory.h"
#include "sys/save.h"
#include "battle/btl_ai_level.h"
#include "battle/battle.h"
static BattleSetup battle;
#define SETUP() (&battle)
int Battle_GetMode(void) { return battle.rule.mode; }
int Port_ZenkaiPackEnabled(void);
''' + loader[fix_start:fix_end] + r'''
static TeamSel selection;
TeamSel *gTeamSel = &selection;
static SaveData save;
SaveData *gSaveData = &save;
static int packEnabled, rules[7], counts[2], controls[2], levels[2][5], seen[2], finished;
int Port_ZenkaiPackEnabled(void) { return packEnabled; }
static int online,gPortNetStagePicker;
const OnlineFighterPick *Port_NetFighterPick(int side,int team) { return 0; }
void Port_NetRememberFighters(int side,int team,const FighterMemorySlot *slots,int count,int stage,int bgm) {}
int Port_NetSession(void) { return online; }
int Port_NetActive(void) { return 0; }
int Port_NetBotSide(void) { return -1; }
int Port_NetBotLevel(void) { return 29; }
void Port_NetUnlocksApply(int side) {}
void Port_NetSharedUnlocksApply(void) {}
int CpuLevel_FromSetting(int setting) { return 13; }
void Battle_ClearWork(void) { seen[0] = seen[1] = 0; finished = 0; }
void BattleSetup_SetRule(int screen, int mode, int bgm, int time, int announcer, int stage, int extra) {
 int values[] = {screen, mode, bgm, time, announcer, stage, extra};
 for(int i = 0; i < 7; i++) rules[i] = values[i];
 battle.rule.mode = mode;
}
void BattleSetup_SetSide(int side, int control, int pad, int count, int handicap, int change, int lead, void *bits) {
 counts[side] = count; controls[side] = control;
 battle.sides[side].memberCount = count;
 battle.sides[side].control = control;
 assert(change == 1);
}
void BattleSetup_SetMember(int side, int member, int chara, int color, int variant, int level, float health, u16 *items) {
 assert(member < counts[side]);
 assert(chara == side * 10 + member);
 assert(color == member && health == 100.0f);
 assert(items == selection.side[side]->member[member].items.id);
 levels[side][member] = level; seen[side]++;
 battle.sides[side].members[member].cpuLevel = level;
}
void BattleSetup_Finish(void) {
 BattleSetup_FixForMode();
 for(int side = 0; side < 2; side++) {
  counts[side] = battle.sides[side].memberCount;
  controls[side] = battle.sides[side].control;
  for(int j = 0; j < counts[side]; j++) levels[side][j] = battle.sides[side].members[j].cpuLevel;
 }
 finished++;
}
static TsProgress progress;
#undef gTsProgress
#define gTsProgress (&progress)
static int sPortStageRows=6;
static unsigned char disk[2][128];
static unsigned int diskSize[2];
static int reads, writes;
int Port_FighterMemoryRead(int solo,void *data,unsigned int size) {
 reads++;
 if(size!=diskSize[solo]) return 0;
 for(unsigned int i=0;i<size;i++) ((unsigned char *)data)[i]=disk[solo][i];
 return 1;
}
int Port_FighterMemoryWrite(int solo,const void *data,unsigned int size) {
 assert(size<=sizeof(disk[solo]));
 writes++;diskSize[solo]=size;
 for(unsigned int i=0;i<size;i++) disk[solo][i]=((const unsigned char *)data)[i];
 return 1;
}
static CharSel soloSelection;
CharSel *gCharSel=&soloSelection;
static CharSelProgress soloProgress;
#undef CSPROG
#define CSPROG (&soloProgress)
''' + text[memory_start:memory_end] + solo[solo_start:solo_end] + r'''
static void checkMemory(void) {
 selection.rows[0]=selection.rows[1]=8;
 selection.side[0]->memberCount=2;selection.side[1]->memberCount=3;
 selection.side[0]->member[1]=(TsMember){.col=3,.row=2,.form=1,.plate=2,.color=1};
 selection.side[1]->member[2]=(TsMember){.col=4,.row=1,.customCol=3,.customRow=1};
 progress.stageCell=19;progress.bgm=0x10B18;
 packEnabled=1;Port_TeamMemoryApply(0);
 TeamSel_Remember();
 assert(!writes && TeamSel_NextRememberedSlot(0,1)==1);
 assert(TeamSel_NextRememberedSlot(0,2)==TS_CUR_MENU && TeamSel_NextRememberedSlot(1,3)==TS_CUR_MENU);
 assert(TeamSel_NextRememberedSlot(0,3)==3); /* adding another fighter still works */
 Port_TeamMemoryApply(1);Port_TeamMemoryPersist();assert(writes==1);
 Port_TeamMemoryReset(); /* starts a fresh selector session */
 selection.side[0]->member[1]=(TsMember){0};
 selection.side[1]->member[2]=(TsMember){0};
 progress.stageCell=0;progress.bgm=0;
 TeamSel_RestoreMemory(&progress.stageCell,&progress.bgm);
 assert(reads==1 && selection.side[0]->member[1].col==3 && selection.side[0]->member[1].plate==2);
 assert(selection.side[1]->member[2].customCol==3 && selection.side[1]->member[2].customRow==1);
 assert(progress.stageCell==19 && progress.bgm==0x10B18);
 assert(TeamSel_NextRememberedSlot(0,2)==TS_CUR_MENU);
 online=1;TeamSel_Remember();TeamSel_RestoreMemory(&progress.stageCell,&progress.bgm);
 assert(writes==1 && reads==1 && TeamSel_NextRememberedSlot(0,2)==2);
 online=0;packEnabled=0;TeamSel_Remember();TeamSel_RestoreMemory(&progress.stageCell,&progress.bgm);
 assert(writes==1 && reads==1 && TeamSel_NextRememberedSlot(0,2)==2);
 packEnabled=1;Port_TeamMemoryReset();Port_TeamMemoryApply(0);
 TeamSel_RestoreMemory(&progress.stageCell,&progress.bgm);assert(reads==1 && TeamSel_NextRememberedSlot(0,2)==2);
}
static void checkSoloMemory(void) {
 soloSelection.stageRows=9;
 for(int side=0;side<2;side++) {
  soloSelection.side[side]=&soloSelection.sideData[side];
  soloSelection.rows[side]=8;
 }
 soloSelection.side[0]->col=5;soloSelection.side[1]->colorPlate=4;
 soloProgress.stage=42;soloProgress.bgm=0x10B18;
 packEnabled=1;Port_TeamMemoryApply(1);
 CharSel_Remember();
 assert(diskSize[0]>0 && diskSize[1]>0 && diskSize[0]!=diskSize[1]);
 Port_TeamMemoryReset();
 soloSelection.side[0]->col=0;soloSelection.side[1]->colorPlate=0;
 soloProgress.stage=0;soloProgress.bgm=0;
 CharSel_RestoreMemory(&soloProgress.stage,&soloProgress.bgm);
 assert(soloSelection.side[0]->col==5 && soloSelection.side[1]->colorPlate==4);
 assert(soloProgress.stage==42 && soloProgress.bgm==0x10B18);
 online=1;
 soloSelection.side[0]->col=2;
 CharSel_Remember();CharSel_RestoreMemory(&soloProgress.stage,&soloProgress.bgm);
 assert(soloSelection.side[0]->col==2);
 online=0;
 Port_TeamMemoryApply(0);
 CharSel_RestoreMemory(&soloProgress.stage,&soloProgress.bgm);
 assert(soloSelection.side[0]->col==2);
}
static void setup(int training) {
 int i, j, bgm = 7, timeLimit = 3, cpuLevel, handicap[2] = {1, 1};
''' + text[start:end] + r'''
}
int main(void) {
 selection.side[0] = &selection.sideData[0];
 selection.side[1] = &selection.sideData[1];
 selection.stage = &selection.stageData;
 selection.stage->stage = 4;
 save.rule[2] = 0; save.rule[5] = 0;
 checkMemory();
 checkSoloMemory();
 for(int a = 1; a <= 5; a++) for(int b = 1; b <= 5; b++) {
  selection.side[0]->memberCount = a; selection.side[1]->memberCount = b;
  for(int side = 0; side < 2; side++) for(int j = 0; j < 5; j++) {
   selection.side[side]->member[j].chara = side * 10 + j;
   selection.side[side]->member[j].color = j;
  }
  for(packEnabled = 0; packEnabled <= 1; packEnabled++) for(int training = 0; training <= packEnabled; training++) {
   setup(training);
   assert(finished == 1 && counts[0] == a && counts[1] == b);
   assert(seen[0] == a && seen[1] == b && controls[0] == 0 && controls[1] == 2);
   assert(rules[0] == 0 && rules[1] == (training ? 6 : 0));
   assert(rules[2] == 7 && rules[3] == (training ? 0 : 3));
   assert(rules[4] == (training ? 1 : 0) && rules[5] == 4 && rules[6] == (training ? 0 : 1));
   for(int side = 0; side < 2; side++) for(int j = 0; j < counts[side]; j++)
    assert(levels[side][j] == (training ? -1 : BtlAiLevel_DuelBase(13)));
  }
 }
 packEnabled = 0; /* Classic Mode and Original both use the single-fighter rule. */
 for(int count = 1; count <= 5; count++) {
  battle.rule.mode = 6;
  for(int side = 0; side < 2; side++) {
   battle.sides[side].memberCount = count;
   battle.sides[side].control = 1;
  }
  BattleSetup_FixForMode();
  assert(battle.sides[0].memberCount == 1 && battle.sides[1].memberCount == 1);
  assert(battle.sides[0].control == 0 && battle.sides[1].control == 2);
  assert(battle.sides[1].members[0].cpuLevel == -1);
 }
}
'''
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / 'teams.c'
    exe = Path(tmp) / 'teams'
    path.write_text(source)
    subprocess.run(['cc', '-std=gnu99', '-fno-builtin', '-fsanitize=address,undefined',
                    '-I' + str(root / 'include'), '-I' + str(root / 'port/include'),
                    '-include', str(root / 'port/include/port_compat.h'), str(path), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
print('Training team setup checks passed (1..5 members per side and Duel isolation)')
