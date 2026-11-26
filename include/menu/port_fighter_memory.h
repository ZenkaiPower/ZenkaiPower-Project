#ifndef MENU_PORT_FIGHTER_MEMORY_H
#define MENU_PORT_FIGHTER_MEMORY_H

typedef struct FighterMemorySlot {
    unsigned char col, row, form, customCol, customRow, plate, color;
} FighterMemorySlot;

enum { FIGHTER_MEMORY_TEAM, FIGHTER_MEMORY_SOLO, FIGHTER_MEMORY_ULTIMATE_TEAM,
       FIGHTER_MEMORY_ULTIMATE_SOLO, FIGHTER_MEMORY_ONLINE, FIGHTER_MEMORY_TOURNAMENT };
typedef struct OnlineFighterPick {
    unsigned char count, hasStage;
    FighterMemorySlot slots[5];
    unsigned char stage[4], bgm[4];
} OnlineFighterPick;
typedef struct OnlineFighterMemory {
    unsigned char enabled;
    OnlineFighterPick mode[2]; /* solo, team */
} OnlineFighterMemory;
const OnlineFighterPick *Port_NetFighterPick(int side,int team);
void Port_NetRememberFighters(int side,int team,const FighterMemorySlot *slots,int count,
                              int stage,int bgm);
static void FighterMemory_StoreWord(unsigned char *bytes, unsigned int value) {
    int i;
    for(i=0;i<4;i++) bytes[i]=(unsigned char)(value>>(i*8));
}
static unsigned int FighterMemory_ReadWord(const unsigned char *bytes) {
    return (unsigned int)bytes[0] | ((unsigned int)bytes[1]<<8) |
           ((unsigned int)bytes[2]<<16) | ((unsigned int)bytes[3]<<24);
}
static int FighterMemory_ValidSlot(const FighterMemorySlot *slot,int cols,int rows,int customRows) {
    return slot->col<cols && slot->row<rows && slot->form<cols &&
           slot->customCol<cols && slot->customRow<customRows && slot->plate<4;
}
#endif
