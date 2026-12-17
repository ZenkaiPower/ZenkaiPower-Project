<!-- readme-only:start -->
<a href="https://zenkaipower.github.io/ZenkaiPower-Project/"><img src="./assets/zp-avatar.png" alt="ZENKAI Power! project page" width="64" align="center"/></a> **Open the [ZENKAI Power! project page](https://zenkaipower.github.io/ZenkaiPower-Project/) for a better viewing experience of this README!**
<!-- readme-only:end -->

# Dragon Ball Z - Sparking! METEOR / Budokai Tenkaichi 3

The **ZENKAI Power!** project aims to provide a complete version of **Dragon Ball Z Sparking! METEOR**, also known as **Dragon Ball Z Budokai Tenkaichi 3**, as if the game had been officially released for PC and mobile. The project also celebrates the different releases of the game by bringing together their unique features into a definitive edition.

## Game Editions

Three localized versions of the game were released on two different consoles between late 2007 and early 2008.

### Sparking! METEOR

<div style="display: flex; gap: 16px; flex-wrap: wrap;">
  <img src="./figs/SLPS-25815-front.jpg" height="120"/>
  <img src="./figs/RDSJAF-front.png" height="120"/>
</div>

Originally released on October 4, 2007, for the PlayStation 2 and Nintendo Wii. It includes several textures that were changed in the Western releases. Its main distinction is a soundtrack featuring original music from the anime, with four more tracks than the Western versions.

### Budokai Tenkaichi 3

<div style="display: flex; gap: 16px; flex-wrap: wrap;">
  <img src="./figs/SLUS-21678-front.jpg" height="120"/>
  <img src="./figs/SLES-54945-front.jpg" height="120"/>
</div>

The Western version was released in Europe as PAL and in North America as NTSC. In addition to its different title, both releases feature a unique 20-track soundtrack composed specifically for the game, an English voice option, and different text font textures compared to the Japanese version. Besides the 50 Hz versus 60 Hz refresh rates, the European release features the Japanese vocal version in the opening theme and includes four additional text languages alongside English: German, Spanish, French, and Italian.

### Nintendo Wii Versions

<div style="display: flex; gap: 16px; flex-wrap: wrap;">
  <img src="./figs/RDSJAF-front.png" height="120"/>
  <img src="./figs/RDSE70-front.jpg" height="120"/>
  <img src="./figs/RDSPAF-front.jpg" height="120"/>
</div>

Both **Sparking! METEOR** and **Budokai Tenkaichi 3** (in both Western versions) were also released for the Wii, bringing the total to six official releases. The main addition was Dragon Net Battle, an exclusive game mode unavailable on the PlayStation 2. It allowed players to connect to the *Nintendo Wi-Fi Connection* (WFC) for online battles with friends, including ranked matches.

<img src="./assets/zp-avatar.png" alt="ZENKAI Power! logo" width="32" align="center"/> The **ZENKAI Power!** project brings the best of these versions together into a single, definitive edition of the game.

## Decompilation Project

This project is only possible thanks to the reverse engineering work of [**Tenkaichi3Decomp**](https://github.com/z3xox/Tenkaichi3Decomp), which reconstructed the original game's source code, making it possible to modify the game and add new features. Many thanks to the project's author and all its contributors.

Some of the new features implemented by **Tenkaichi3Decomp** and inherited by **ZENKAI Power!** are listed below.

### Multi-Language and Translations

Support for multiple languages, including the official translations from the European version.

Fan translations can also be added to the game, although they are not included in the installation package.

<img src="./figs/language-selection.gif" alt="Language selection" width="320" data-carousel-caption="Multi-language support."/>

### Alternative Clash Controls

An optional control mode for *clashes* replaces analog stick rotation with repeated presses of the attack button. The alternative input is now shown in the bottom-left corner of the screen.

<img src="./figs/clash-tap.gif" alt="Clash controls" width="320" data-carousel-caption="Alternative button-tapping input for clashes."/>

### Disc Fusion

The *Disc Fusion* game modes can be unlocked and played.

<img src="./figs/disc-fusion.gif" alt="Disc Fusion" width="320" data-carousel-caption="Disc Fusion game modes unlockable."/>

### Autosave

<div style="display: flex; align-items: center; gap: 8px;">
  <span>With Autosave enabled, the game saves your progress automatically. The icon shown here appears while saving.</span>
  <img
    src="./figs/autosave-crop.gif"
    alt="Animated saving indicator"
    width="32"
    style="background: white; padding: 2px; border-radius: 4px;"
    data-carousel-caption="Automatic saving when this icon is shown."/>
</div>

### Higher 3D Resolutions

3D battles can now be played at resolutions higher than 640×480.

### Texture Replacement

Higher-resolution texture packs can be added to the game.

### Video Options

New video options include *V-Sync*, *Frame Skipping*, and *Frame Interpolation*. These allow the game to run at frame rates above the NTSC version's original 30 FPS.

**ZENKAI Power!** improves frame interpolation during camera and character movement, addressing distorted character models, incorrect stage geometry, and uneven frame pacing. When performance drops, interpolation falls back to the game's original frames and restores intermediate frames gradually as performance recovers. These changes improve visual smoothness without increasing the game's simulation speed.

### Online Multiplayer

The connection method used to connect two players online was adapted from **Tenkaichi3Decomp**.

### Native Text

Menu text previously displayed as texture images has been replaced with native text.

### Auto-Skip Intro

In-game options to skip the opening movie and/or logos and copyright screens on startup.

## Added Features

**ZENKAI Power!** also introduces new features to provide an authentic experience.

### Widescreen Support

Both battles and menus now support widescreen displays, going beyond the original releases' 4:3 aspect ratio.

<img src="./figs/ratio-battle.gif" alt="Screen ratio in battle" width="320" data-carousel-caption="Widescreen support for battles."/>

Each menu was carefully adapted by hand for widescreen support, using a different approach from **Tenkaichi3Decomp**. Battles use the same approach as **Tenkaichi3Decomp**.

<img src="./figs/ratio-menu.gif" alt="Screen ratio in menu" width="320" data-carousel-caption="Widescreen support for menus."/>

### Keyboard and Mouse Support

Keyboard and mouse support allows the game to be played without a controller. The mouse can also be used to navigate menus.

<img src="./figs/mouse.gif" alt="Mouse support" width="320" data-carousel-caption="Mouse support for menus."/>

### New Options in the *Options Menu*

New options have been added directly to the game's *Options Menu*, providing more ways to configure the game.

Two original options were removed or replaced:
- **Screen Position** was removed because it was designed to shift the picture on a PS2-era TV. **Screen > Video Settings** provides display controls for modern screens.
- **Button Setup** is replaced by **1P Controller** and **2P Controller** so each player can configure their gamepad and, on desktop, mouse and keyboard bindings independently.

### Game Edition Selection

You can switch between **Sparking! METEOR** and **Budokai Tenkaichi 3**, including each version's exclusive soundtrack and textures. Switching editions does not affect save data or game progress. However, additional BGM can be unlocked in **Sparking! METEOR**, just as in the original release.

<img src="./figs/game-mode.gif" alt="Game edition selection" width="320" data-carousel-caption="Switch between Sparking! METEOR and Budokai Tenkaichi 3."/>

### Unlockable BGM

Like the original release, toggling to the Sparking! METEOR edition change the game's soundtrack to the anime's original music and allows the five unlockable BGM tracks to be available by completing specific requirements.

### Minor Modifications

*Dragon History* episode conclusion badge (the circle with a star) now varies based on the highest difficulty level used to complete the episode. The star appears in three different sizes depending on the difficulty level (Easy, Normal, Hard).

Leaving *Ultimate Battle* or *Ultimate Training* after progress was made will now prompt the player to save their progress on exit.

The *Character Reference* menu now include both Japanese and US voice actors credits for each character.

A filter was added to stop displaying ®, ™, and © symbols.

## Dragon Net Battle

*Dragon Net Battle* has been adapted to work over LAN or online. The connection method between two players was adapted from **Tenkaichi3Decomp**.

For LAN play, both players only need to set a player name and connect to the same local network. Casual game modes are available over LAN.

Online play allows players to connect over the internet for casual or ranked matches. Players must create a username and receive a user code for their account.

⚠️ Keep your username and user code somewhere safe, as both are required to log in to online mode. Do not share your user code or `savegame/net_account.dat` file.

⚡ For [**Sparking! Changes**](#sparking-changes), both players must use saves with the changes enabled. Otherwise, the battle uses **Classic Mode** for both players.

<img src="./figs/dragon-net-battle.gif" width="320" data-carousel-caption="Dragon Net Battle LAN and online mode."/>

Online mode includes:

- Casual battles
  - 1 vs 1
  - Team Battle
  - 10 DP Team Battle
  - 15 DP Team Battle
  - 20 DP Team Battle
- Ranked battles
  - 1 vs 1
- Global player rankings

<img src="./figs/dragon-net-battle-menu.gif" width="320" data-carousel-caption="Online ranking battle and global ranking leaderboard."/>

Ranked mode is based on the original game's scoring system.

<img src="./figs/ranking-points.gif" width="320" data-carousel-caption="Ranked battles are based on the original game's scoring system."/>

## Mobile Version

**ZENKAI Power!** is available for Android.
A similar project is the **[Tenkaichi3DecompAndroid](https://github.com/dfdx047/Tenkaichi3DecompAndroid)**.

⚠️ It currently requires a device running **Android 10 or later**, an **ARM64 CPU**, and support for **Vulkan**.

### Touchscreen Menus

The game's menus have been adapted for touchscreen devices, similar to the Mouse support on PC.

<img src="./figs/touchscreen-menus.gif" alt="Touchscreen support" width="320" data-carousel-caption="Touchscreen menus for mobile devices."/>

### Virtual Gamepad

During battles, a virtual gamepad can be displayed on the screen, allowing players to control the game without a physical controller.

The virtual gamepad uses original game artwork for the buttons.

<img src="./figs/touchscreen-battle.gif" alt="Virtual gamepad" width="320" data-carousel-caption="Virtual touchscreen gamepad for mobile devices using game artworks."/>

### Gamepad Support

Gamepad support is available for Android devices, allowing players to use a controller instead of the touchscreen.

## Original-Game Fixes

The original game contains some bugs and glitches, including missing electrical auras after rematches, unavailable fighter slots that can still be selected, incorrect CPU behavior, and audio and text errors. **ZENKAI Power!** corrects some of these issues and adds safeguards against crashes and memory corruption, as listed below.

| Area | Fix |
|---|---|
| Mission 100 team selection | Prevents selecting the fifth slot in four-fighter missions. |
| Electrical auras | Restores missing lightning effects after battle rematches. |
| Team switching | Allows CPU and player teammate switches in Duel when transformations are disabled. |
| Character AI | Applies each character's correct default AI when initializing equipped items. |
| Random number generation | Restores a missing step in the original random number generator. |
| Sound effects | Prevents play and stop commands from being dropped when the sound queue fills. |
| Battle memory | Prevents battle memory allocations from overflowing into neighboring memory. |
| File loading | Prevents a crash when the file-request queue fills. |
| Stereo music | Preserves left/right separation instead of collapsing stereo BGM to mono. |
| English text | Corrects dialogue grammar, Frieza/Nuova Shenron/Super Saiyan spelling, the Kaioken Kamehameha and Gigantic Rock Throw move names, and a duplicated phrase in Super Saiyan 4 Gogeta's biography. |
| Ultimate Battle missing BGM | Mission 80, Mission 100 and Survival's third course now play the opening Super Survival (Instrumental) theme as looping battle music. 🎵 |

🎵 Both **Sparking! METEOR** and **Budokai Tenkaichi 3** use 24 built-in battle BGM slots, numbered **0–23**, although the Western music selection exposes only 20. Slots 20–23 contain **Super Survivor** variations in the Japanese release but silent audio in the Western release. Mission 80 and Survival’s third course select slot 21, while Mission 100 selects slot 20, leaving these battles without music. Although the original developers’ intent is unknown, **ZENKAI Power!** treats this omission as an oversight and plays the existing Super Survivor instrumental opening theme as looping battle music in those missions, without adding a selectable BGM entry in other modes. Installing the Japanese disc content and selecting **Sparking! METEOR** edition mode plays the corresponding Japanese tracks instead.

## Sparking! Changes

The features above bring the original game to modern platforms, with native controls for menus and battles and content from its different editions brought together in one definitive version, along with fixes for original game bugs and glitches. **Classic Mode** preserves this experience, retaining the original gameplay and progression.

⚡ **Sparking! Changes** goes a step further, introducing small additions and refinements to the classic game while staying true to the spirit of the *Sparking! / Budokai Tenkaichi* franchise. These changes are optional and enabled by default. To disable them, turn **Classic Mode** on under **Options > General** at the start of a new save. This choice is permanent for that save and disables all the features below.

### Training Settings

Add a pause menu to the training mode, allowing players to adjust training settings like health, ki and blast stock auto regeneration.

<img src="./figs/training-settings.gif" width="320" data-carousel-sparking="true" data-carousel-caption="Training mode with team battles and health, ki, and blast stock regeneration toggles."/>

### Battle Preferences

Optionally remember your characters, stage, and music when exiting the game. In team battles, confirming the last remembered character moves the cursor to **END**.

### Difficulty

Game modes raises base CPU difficulty, making the game a little more challenging. Duel retains the original five levels. Max CPU level stays the same and no CPU level or behavior was changed or added to the game.

### Story Restrictions

In the first episode of *Dragon History*, Goku (Early) Kaioken Attack, Genki Dama and Kaioken ability was disabled, to be accurate with the history. It also disables Goku (Early) special Kienzan blast on Saiyan Saga, for the same reason.

### Presentation Changes

**Oozaru Transformations**

Characters that previously required Power Ball to transform into a Great Ape now use the stage's full moon when available.

**Goku (Mid)'s Genkidama**

Based on Sparking! NEO / Budokai Tenkaichi 2, Goku (Mid)'s Genkidama / Spirit Bomb now appears above the stage after gathering energy and grows with each of its three charges. The Ultimate's ball size reflects the energy gathered.

<img src="./figs/genkidama.gif" alt="Goku (Mid)'s growing Genkidama" width="320" data-carousel-sparking="true" data-carousel-caption="Goku (Mid)'s Genkidama grows above the stage as he gathers energy."/>

**Perfect Cell's Transformation**

Perfect Cell's transformation into Super Perfect Cell now includes a sequence showing Semi-Perfect Cell self-destructing.

<img src="./figs/cell-transformation.gif" alt="Cell's self-destruct transformation" width="320" data-carousel-sparking="true" data-carousel-caption="A new sequence for Super Perfect Cell Transformation."/>

### Starting Characters and Stages

Ready to play *Dragon History* one more time?

Inspired by other Dragon Ball games that start with a limited roster and require players to unlock the remaining characters, **ZENKAI Power!** introduces a similar progression. Instead of starting with 132 characters unlocked, you begin with just 10. The rest of those 132 characters can be unlocked through Dragon History. The remaining characters in the game's full roster of 161 are unlocked as usual, just as in the original releases.

Stages follow a similar progression: you begin with 15 stage entries unlocked instead of the original 27. The other 12 starting entries now unlock by completing specific Dragon History episodes. The remaining 8 entries in the full selection of 35 retain their original unlock requirements.

<img src="./figs/initial-characters.gif" width="320" data-carousel-sparking="true" data-carousel-caption="Start with 10 characters and 15 stages. Unlock more through Dragon History."/>

### Manual Lock-On

You can now manually unlock from an opponent. Automatic lock-on and searching stay disabled until you choose to resume searching.

<img src="./figs/lock-on.gif" alt="Manual lock-on control" width="320" data-carousel-sparking="true" data-carousel-caption="Manually unlock from your opponent and choose when to resume searching."/>

### *Dragon World Tour*

Tournament opponents now follow *Dragon History* progression. The CPU roster includes characters you have unlocked, plus the character rewards from every available saga. Brackets favor different characters before adding alternate incarnations or transformations. *World Martial Arts Big Tournament*, *Cell Games*, and *Otherworld Tournament* become available after clearing the *Android Saga*.

CPU-only matches are resolved using DP-weighted odds, giving stronger characters a greater chance of advancing, not the original 50/50 change. *Yamcha Game* uses Desert stages that progress from noon to evening, then night for the final fight.

### Battle Changes 

**Goku (End) Super Saiyan 2**

Goku (End) Super Saiyan 2's first Blast 2 is now Super Kamehameha, and his Ultimate Blast is now Instant Kamehameha.

**Tiered Kaioken**

Kaioken now has three tiers: Kaioken, Kaioken x3, and Kaioken x4. Activation selects the highest tier you can afford. Activating it again while it is active upgrades to a higher tier. Higher tiers increase the stat bonuses and HP drain.

**Ginyu's Body Change**

*Body Change* now selects Goku (Mid), Kid Gohan, Krillin, or Vegeta (Scouter). While Ginyu's self-injury power-up is active, the choices change to Super Saiyan Goku (Mid), Piccolo (Early), or Frieza (Final Form).

<img src="./figs/body-change.gif" alt="Ginyu's revised Body Change" width="320" data-carousel-sparking="true" data-carousel-caption="Use Ginyu's self-injury power-up to change which bodies Body Change can select."/>

## Installation

To install the game, you must own a copy of the North American NTSC PlayStation 2 version of **Dragon Ball Z Budokai Tenkaichi 3**. Other versions are optional to add extra content and unlock some of the features listed above, including *Dragon Net Battle*.

Check the [**releases page**](https://github.com/ZenkaiPower/ZenkaiPower-Project/releases/latest) for latest version and changelog.

<div style="display: flex; gap: 16px;">
  <div style="flex: 1 1 0; min-width: 0;">
    <h3>Desktop</h3>
    <p>Download <strong>Windows</strong> or <strong>Linux</strong> <code>.zip</code> files, extract them, and follow the installer's instructions.</p>
    <div style="text-align: center;"><img src="./figs/setup-desktop.gif" alt="Desktop installer" height="240" data-carousel-caption="Install the desktop version using your original game disc."/></div>
    <p>🖥️ On Desktop, the setup can auto-update to a new version when it's available.</p>
  </div>
  <div style="flex: 1 1 0; min-width: 0;">
    <h3>Android</h3>
    <p>Download the <strong>Android</strong> <code>.apk</code> file, install it on your Android device, and follow the instructions in the app.</p>
    <div style="text-align: center;"><img src="./figs/setup-android.gif" alt="Android installer" height="240" data-carousel-caption="Install the Android version using your original game disc."/></div>
  </div>
</div>

⚠️ No game files are distributed with the **ZENKAI Power!** project. The logos shown above on the setups is extracted from the original game discs.

### Game Versions Discs Supported

- **North America - PlayStation 2** (**Required** `SLUS-21678`): Installs the base game.
- **Europe - PlayStation 2** (Optional `SLES-54945`): Adds the official Spanish, German, French, and Italian translations and restores the game opening soundtrack.
- **Europe - Wii** (Optional `RDSPAF`): Adds the Dragon Net Battle mode, exclusive to the Wii version. Required for playing LAN or online.
- **Japan - PlayStation 2** (Optional `SLPS-25815`): Adds Japanese to Language Selection and imports Sparking! METEOR content, including title screen artwork and the anime soundtrack. Reimport the Japanese disc if you installed it before Japanese language support was added.

## Licenses

**Tenkaichi3Decomp** is licensed under the [GNU Affero General Public License v3.0](https://github.com/z3xox/Tenkaichi3Decomp/blob/main/LICENSE). The **ZENKAI Power!** project follows the same licensing model and is licensed under the [GNU Affero General Public License v3.0](./LICENSE).

This means that the source code of both **Tenkaichi3Decomp** and **ZENKAI Power!** is freely available for anyone to use, modify, and redistribute, provided that any distributed modified versions remain ***open-source under the same license***.

Licenses for third-party components used in **ZENKAI Power!** can be found in the `licenses` folder of the game's installation package.

## Legal

**ZENKAI Power!** is an unofficial fan modification of **Dragon Ball Z Sparking! METEOR** and **Dragon Ball Z Budokai Tenkaichi 3**. It is not affiliated with, sponsored by, or endorsed by Bandai Namco Entertainment, Bird Studio, Shueisha, Toei Animation, or any other rights holder. The project's open-source licenses do not grant rights to the original games content. This project is intended for educational and personal entertainment purposes. Users must supply their own legally obtained game discs. This project does not distribute disc images or original game content.
