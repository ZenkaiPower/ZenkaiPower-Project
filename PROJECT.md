## ZENKAI Power!

This is the repository for the ZENKAI Power! project, including the source code, assets, and tools for building and releasing.

### Build & Release

The following instructions are for buiding and releasing a new version.

#### Setup

Requires `Docker`.

See [DOCKER.md](DOCKER.md) for image build and publishing instructions.

#### Prepare

Set `version` in [game-info.json](game-info.json) without a `v` prefix. 

Use three version numbers: `major.minor.patch` (for example, `1.2.3`).

- **Patch releases:** bug fixes, performance improvements, translation updates, and small refinements to existing features.
- **Minor releases:** new features or substantial changes to existing behavior. Increment the middle number and reset the last number to zero.
- **Major releases (first number):** major milestones or changes that break compatibility.

Confirm `source` points to this project's GitHub repository.

#### Build

Build Windows, Linux, and Android using the published Docker image.

```powershell
.\commands\build.ps1
```

#### Sign

Update the [online build allowlist](server/data/game_data_signature.json) from the final desktop ZIPs and Android APK in `release/`.

```powershell
.\commands\sign.ps1
```

#### Deploy

Deploy changes to the matchmaking server.

```powershell
.\commands\deploy.ps1
```

#### Release

Create a new tag in GitHub with the same version as in `game-info.json`. The tag name must be prefixed with `v`.
![](figs/new_tag.png)

Release title:

```
ZENKAI Power! <version with v>
```

Release description follows the format:

```
**ZENKAI Power!**
---
**Version: <version without v>**

⚠️ <Important 1 if any, e.g., "This release must be installed manually by replacing the existing installation files.">
⚠️ <Important 2 if any>

**Added** <if any>
- Item 1 <with subtitems need ":", with no subitems need ".">:
  <figure here if any>
  - Subitem 1.
    <figure here if any>
  - Subitem 2.
    <figure here if any>
- Item 2:
  - Subitem 1.
  - Subitem 2.
- Item 3.

**Changed** <if any>
- Item 1
- Item 2
- Item 3

**Fixed** <if any>
- Item 1
- Item 2
- Item 3
```

### Bot

Compile the bot for all platforms.

```Powershell
.\commands\bot-build.ps1
```

Generate a new bot credential. This will generate [bot.local.json](server/bot.local.json) with the new credential.

```powershell
.\commands\bot-config.ps1
```

Deploy the bot to the server.

```powershell
.\commands\deploy.ps1
```

Copy the [bot.local.json](server/bot.local.json) to the same directory as the bot executable. The bot will read the credential from this file.

### Server Managment

#### Server Credentials ⚠️

Server credentials are stored in `server/cloudflare.local.json`. This file is not included in the repository for security reasons. To deploy the server, you must create this file with the following structure:

```json
{
  "account_id": <account_id>,
  "api_token": <api_token>,
  "database_id": <database_id>
}
```

#### Factory Reset Server ⚠️

Use `-DryRun` to preview the affected tables and row counts.

```powershell
.\commands\factory-reset-server.ps1 -DryRun
```
For a reset, stop
the Worker first and type `CLEAR` when prompted.

```powershell
.\commands\factory-reset-server.ps1
```

### Website

Start the local website preview on port 4000.

```powershell
.\commands\website-start.ps1
```

Stop the local preview.

```powershell
.\commands\website-stop.ps1
```
