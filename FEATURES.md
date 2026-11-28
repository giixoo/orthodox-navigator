# Orthodox Navigator features

A two-panel console file manager in the spirit of DOS Navigator, made as a developer's pocket knife: open it from
the command line with `on`, do the job, leave. Windows, Linux and macOS.

Each part has its help page inside the program (**F1** where you are); the links below go to the same pages in
[rust/help](rust/help/index.md). The pictures are taken from the real program by
[utils/screenshots](utils/screenshots/README.md).

- [Panels](#panels)
- [Command line and your shell](#command-line-and-your-shell)
- [Menu and help](#menu-and-help)
- [Viewer, editor and preview](#viewer-editor-and-preview)
- [Compare files and git](#compare-files-and-git)
- [Developer tools](#developer-tools)
- [Find files and filter](#find-files-and-filter)
- [Batch rename](#batch-rename)
- [Drives, favourites and folder history](#drives-favourites-and-folder-history)
- [Remote panels: SFTP and FTP](#remote-panels-sftp-and-ftp)
- [Archives](#archives)
- [Directory tree](#directory-tree)
- [Attributes, Temp panel, file colours](#attributes-temp-panel-file-colours)
- [User menu and file commands](#user-menu-and-file-commands)
- [System monitor](#system-monitor)
- [Calculator](#calculator)
- [Colour themes](#colour-themes)
- [Orthodox game](#orthodox-game)
- [Mouse](#mouse)

## Panels

![Two panels: a project in git on the left with its marks and branch, its previous version on the right](docs/screenshots/panels.png)

Two file panels side by side, with the command line under them and the F-key bar at the bottom. The key bar
shows the F-keys, then as many other shortcuts as fit (`^L` is Ctrl+L); click one to press it. On Windows, hold
Shift, Ctrl or Alt and the bar shows what the keys do with it.

- **Git** status next to each name: **M** modified, **A** added, **?** untracked, **U** conflict, **•** changes
  inside a folder. The current branch shows above the file info (`git: main`).
- **One or two panels**: Ctrl+P hides the other panel and brings it back as it was. Ctrl+← / Ctrl+→ make the
  panel narrower / wider, or drag the border with the mouse. Ctrl+U swaps them.
- **Views and sorting**: Ctrl+B brief / full view, Ctrl+H hidden files, Ctrl+F3 ... Ctrl+F6 sort by name,
  extension, time, size (again to reverse), Ctrl+R re-reads the folder.
- **Quick search**: Alt+letter jumps to names starting with what you type.
- **File operations**: F5 copy, F6 move, Shift+F6 rename in place, F7 make folder (nested paths work), F8 / Del
  to the Recycle Bin or Trash, Shift+F8 delete permanently; overwrite prompts. They work on the selected files,
  or the one under the cursor.

![The same panels in the DN Blue theme, with two files selected](docs/screenshots/panels-blue.png)

**Selecting**: Insert selects the file under the cursor, Shift+arrows select the files the cursor passes over,
Gray + / Gray − select / unselect by mask, Gray * inverts, right click marks. The info line shows how many files
are selected and their size.

Help: [Panels](rust/help/panels.md)

## Command line and your shell

Started with `on` (a small shell function for PowerShell, bash or zsh), commands you type in the file manager
run **in your own shell session**: your aliases, functions, modules and variables work, and a `cd` in a command
is followed. The file manager steps aside while the command runs and comes back exactly as it was. When you
quit (Alt+X), your shell is in the folder of the active panel, and every command you ran is in your shell's
history.

| Key | What it does |
|---|---|
| **Enter** | run the command (empty line: open the file under the cursor) |
| **Ctrl+O** | user screen: the console with the output of earlier commands and a prompt; Ctrl+O again for the panels |
| **Ctrl+E / Ctrl+Shift+E** | previous / next command, from your shell's history too |
| **Ctrl+Enter** | put the file name on the command line |
| **Ctrl+[ / Ctrl+]** | put the left / right panel's folder on the command line |
| **Ctrl+Ins** | copy the command line (or the file name) to the clipboard |

`cd`, `cd ..`, `~` and drive letters change the active panel's folder; `exit` quits.

Help: [Command line and user screen](rust/help/cmdline.md)

## Menu and help

![The File menu open over the panels](docs/screenshots/menu.png)

**F10** (or a click on the top row) opens the menu: File, Disk, Utilities, Panel, Options. Every command is
there with its key.

![The help page for the panels](docs/screenshots/help.png)

**F1** opens help for the place you are in, with links between pages like Far Manager's help: Tab picks a
link, Enter opens it, Backspace goes back. The pages are Markdown files built into the program.

Help: [Index](rust/help/index.md), [How to use help](rust/help/help.md)

## Viewer, editor and preview

![The viewer showing a Rust file with syntax colours](docs/screenshots/viewer.png)

**Viewer (F3)**: text with syntax colours, or any file in hex.

- Code pages UTF-8, Windows-1251, DOS-866 and UTF-16 (F8); UTF-16 files, such as what PowerShell's `>` writes,
  are recognised by themselves.
- F2 wraps long lines, F4 switches to hex, F5 formats JSON and XML, F6 turns syntax colours on and off.
- F3 on a folder counts its size instead.

Syntax colours cover Rust, C/C++, C#, Java/Kotlin, JS/TS, Go, Python, shell, PowerShell, batch, SQL, JSON,
TOML/INI, YAML, XML/HTML, CSS, Markdown, Lua, Ruby, Makefile and Dockerfile.

![The editor with a Rust file open](docs/screenshots/editor.png)

**Editor (F4, Shift+F4 for a new file)**: keeps the file's encoding (UTF-8 with or without BOM, UTF-16,
Windows-1251), its line endings and its indentation style.

- Selection with Shift+arrows or the mouse, and copy / cut / paste with the system clipboard.
- Undo / redo (Ctrl+Z / Ctrl+Shift+Z), delete line (Ctrl+Y), duplicate line (Ctrl+D).
- Tab / Shift+Tab indent and unindent the selected lines.
- Search (F7 / Shift+F7) and go to line (Ctrl+G).

![The left panel lists the files; the right panel previews the one under the cursor](docs/screenshots/preview.png)

**Preview (Ctrl+L)**: the other panel shows the file under the cursor with syntax colours, or a summary of a
folder (files, size, git branch), and follows the cursor. Tab (or a click) gives it the keyboard; it then
scrolls and has the viewer's keys. Tab or Esc goes back to the files.

Help: [Viewer](rust/help/viewer.md), [Editor](rust/help/editor.md), [Preview panel](rust/help/preview.md)

## Compare files and git

![Side-by-side comparison of main.rs with its previous version](docs/screenshots/compare.png)

**Shift+F3** compares the file under the cursor with the file of the same name in the other panel (or the one
under its cursor), side by side: **~** changed, **−** only on the left, **+** only on the right. F7 / Shift+F7
go to the next / previous change.

![git diff of main.rs: HEAD on the left, the working copy on the right](docs/screenshots/gitdiff.png)

**Alt+F3** compares the file with its last committed version (git HEAD), the same way.

Help: [Compare files and git](rust/help/diff.md)

## Developer tools

![The JWT decoder showing a token's header and payload](docs/screenshots/tools.png)

**F2** opens a set of small tools; the output follows as you type.

- **Encoding**: Base64 encode / decode, URL encode / decode.
- **Escaping**: JSON string escape / unescape, HTML/XML escape / unescape.
- **JWT**: decode and verify (HS256/384/512, with the secret), and sign (HS256).
- **SHA-256**.
- **Regex tester**: matches highlighted, groups listed; Ignore case and Multi-line.
- **Generators**: GUIDs, Lorem ipsum, passwords (length, symbols, no look-alikes); F6 makes new ones.

The text tools start with the file under the cursor in Input. You can also type, paste or load another file
(F3). F2 copies the output, F5 saves it, F4 moves it into Input to chain tools. Each tool keeps its settings
between runs; JWT secrets are kept only until ON closes.

Help: [Developer tools](rust/help/tools.md)

## Find files and filter

![Find results: the .rs files containing "cache" as the panel's list](docs/screenshots/find.png)

**Find files (Alt+F7)** searches the current folder and everything below it.

- Search by name masks (`*.rs;*.toml`) and, optionally, by text the files contain, in any case; UTF-16 files
  are searched too.
- The results become the panel's list, and F3, F4, F5 and the other file keys work on them.
- Enter on a result goes to its folder with the cursor on it, and `..` returns.

![The filter dialog listing the extensions in the folder with their counts](docs/screenshots/filter.png)

**Filter (Ctrl+F)** shows only files matching masks (`*.rs;*.toml`), or hides some with `-*.log`. The list
under the masks has every extension in the folder with how many files have it; Space ticks one. Folders are
always shown.

Help: [Find files](rust/help/find.md), [Panels → Filter](rust/help/panels.md#filter)

## Batch rename

![Batch rename of five photos with the pattern lisbon-[Y][M][D]-[C]](docs/screenshots/rename.png)

**Alt+F6** renames the selected files from a pattern. The list shows every old name and its new one as you
type, and nothing is renamed until you press Enter.

| Placeholder | Becomes |
|---|---|
| `[N]`, `[N2-5]` | the old name, or letters 2 to 5 of it |
| `[E]` | the old extension |
| `[C]` | a counter, with start, step and digits |
| `[P]` | the folder's name |
| `[DATE]`, `[TIME]`, `[Y] [M] [D] [h] [m] [s]` | the file's date and time |

Find / replace and lower / UPPER case apply to the whole new name. Names that can't be used (twice the same,
already taken, bad characters) show in red. Files may swap names safely: ON renames them through temporary
names.

Help: [Batch rename](rust/help/rename.md)

## Drives, favourites and folder history

![The drive list with drives, the Temp panel, three favourites and the remote connections](docs/screenshots/drives.png)

**Alt+F1 / Alt+F2** list the drives, the Temp panel, your favourite folders and your remote connections, for
the left / right panel.

- Favourites get names you choose (Work, Movies, Docs...): F7 adds the panel's folder, F4 renames, F8
  removes, Ctrl+↑ / Ctrl+↓ reorder.
- Digits 1-9 jump to a favourite, a letter to a drive.
- **Ctrl+D** adds the current folder without opening the list.

**Folder history (Alt+Backspace)**: the folders you were in, newest first; type to filter, Del removes one.

Help: [Drives and favourites](rust/help/favorites.md)

## Remote panels: SFTP and FTP

A panel can show a folder on a server over **SFTP** or **FTP / FTPS**. You work on it like a local one:
browse, view, edit (saving uploads), copy both ways (also between two servers), make folders, rename, delete.

- **Connections** are saved in the Remote part of the drive list (Ins new, F4 edit, F8 delete).
- **SFTP** uses the system's `sftp` (OpenSSH): your `~/.ssh/config`, keys and ssh-agent work as in a terminal.
  New server keys are shown for you to trust.
- **FTP / FTPS** use `curl`. A self-signed FTPS certificate (a NAS, a router) can be accepted for that
  connection.
- **Passwords** are asked inside ON (this needs OpenSSH 8.4+). Saved ones are encrypted with a master password
  that is asked once per session.

Help: [Remote panels](rust/help/remote.md)

## Archives

![The panel browsing inside release-0.2.zip](docs/screenshots/archive.png)

**Enter** on an archive browses inside it like a folder: `.zip` (and `.jar`, `.nupkg`, `.docx`...), `.tar`,
`.tar.gz` / `.tgz`. F3 views a file, Enter opens it, F5 extracts. Archives are read-only for now.

## Directory tree

![The directory tree of drive O:](docs/screenshots/tree.png)

**Alt+F10** shows the folders as a tree. `[+]` opens a folder (→ or a click), `[-]` closes it (←), Enter goes
there in the panel.

Help: [Directory tree](rust/help/tree.md)

## Attributes, Temp panel, file colours

![The attributes dialog for Cargo.toml](docs/screenshots/attrs.png)

**Attributes (Ctrl+A)**: read-only, hidden, system, archive on Windows (read / write / run elsewhere), and the
time the file was changed. Works on the selected files.

**Temp panel**: a list of files and folders from anywhere, to work on them together (copy, view, edit, rename).
Open it from the drive list; with the Temp panel in the other panel, F5 adds files to it instead of copying.
F8 in it only takes files off the list.

**File colours**: files get colours by name (programs, archives, documents, images, junk...). Options → File
colours edits the list: `colour = masks`, with a theme colour, one of the 16 colours or `#rrggbb`.

Help: [Panels → Temp panel, Colours](rust/help/panels.md#temp-panel)

## User menu and file commands

**F9** opens your own commands, one key away, in three parts:

- **For this kind of file**: the file commands (Options → Commands for file types). The one named `Enter` runs
  when you press Enter on such a file: `*.py` → `python "!.!"`.
- **For this folder**: the `.on-menu` file in the folder or the nearest one above it. Put one in each project
  for build, test, deploy...
- **Global**: the same everywhere.

```
&Build = cargo build --release
&Test and lint =
    cargo test
    cargo clippy
```

Macros: `!.!` the file name, `!` the name without extension, `!\` the folder, `!&` the selected files, `!@` a
file listing them.

Help: [User menu and file commands](rust/help/usermenu.md)

## System monitor

![The system monitor: CPU per core, memory, network, disks and processes](docs/screenshots/sysmon.png)

**Alt+F5** shows the machine at a glance, refreshed every second.

- **CPU**: total load with history, and a bar for each core.
- **Memory**: RAM and swap.
- **Network**: speeds per interface, with totals.
- **Disks**: used and free space.
- **Processes**: sorted by CPU or memory (F6), and F8 kills one after asking.

Bars turn yellow at 70% and red at 90%.

Help: [System monitor](rust/help/sysmon.md)

## Calculator

![The calculator showing 1920 * 1080 in decimal, hex, binary, octal and exponent form](docs/screenshots/calc.png)

**Ctrl+F2**: type an expression and the result shows at once in DEC, HEX, BIN, OCT and EXP.

- Numbers can be `0xFF` or `$FF`, `0b1010`, `0o17`, `1e6`.
- Operators are `+ - * / %` and `^` (power), with brackets.
- **Copy** puts the chosen form on the command line, and **Evaluate** replaces the expression with its value.

Help: [Calculator](rust/help/calc.md)

## Colour themes

![The theme list with VS Code: Monokai previewed on the panels behind it](docs/screenshots/themes.png)

**Ctrl+T** offers several kinds of theme, and moving through the list previews each one at once:

- **DN Gray** and **DN Blue**: DOS Navigator's own colours.
- **Every VS Code theme** installed on the computer, built-in and from extensions.
- **VS Code (current theme)**: always matches VS Code.

Colours are sent as exact 24-bit values; set `ON_COLORS=16` to use the terminal's own 16-colour palette.

Help: [Colour themes](rust/help/themes.md)

## Orthodox game

![The Orthodox game with falling blocks](docs/screenshots/game.png)

**Ctrl+G**: falling blocks; fill whole rows to clear them. ← → move, ↑ rotates, Space drops, F3 pauses. The
best score is kept.

Help: [Orthodox game](rust/help/game.md)

## Mouse

- Click selects a file, and double click opens it: it runs a program, enters a folder, or goes up on `..`.
- Right click marks files, and the wheel scrolls.
- Drag the border between the panels to resize them.
- The key bar, the menu row and dialog buttons are clickable, and `[■]` in a window's corner closes it.
