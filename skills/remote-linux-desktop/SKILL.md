---
name: remote-linux-desktop
description: Configure and fix the user's own Linux desktop over SSH, including panels, docks, autostart, CPU and RAM performance, audio effects routing, game launchers and mods, GPU memory crashes and Android emulators, with live verification before calling anything done.
---

# Remote Linux Desktop

Configure and fix the user's own Linux desktop over SSH, with live verification before anything is called done. Done means the behavior the user sees was observed working, including across the reboot, login, or app restart that used to break it.

## Inputs and outputs

- Inputs: SSH access to the machine, its config files or repo, the exact app or behavior requested, and a screenshot or description of the broken surface.
- Outputs: the applied change, live verification evidence, and one named test still owed by the user, if any.
- Prerequisites: see Requirements below. Ask for any missing input instead of guessing it.

## Before changing anything

- Read the machine notes and config repo the user already keeps for that computer, and work in the live config locations they point to rather than inventing new ones.

- Check what is actually running before editing, including the compositor or window manager, the session type, the panel and dock processes, and which config files those processes loaded.

- Snapshot the current state first when the user keeps a config repo, and back up any file you are about to change in a way the user can restore.

- Install or launch the exact app the user named, and say so before substituting a near equivalent such as a different store client, file manager or chat client.

- Never pipe, store or repeat a sudo password over SSH, even when the user offers it. Give the user the exact install command to run themselves, continue with the parts that need no sudo, and resume once they confirm it ran.

- Check the package manager state before handing over an install command, including configured repositories, whether their databases exist, and whether the named packages resolve. A custom repository with a missing database makes a plain install fail, and refreshing databases on a rolling release belongs with a full upgrade rather than a partial one, so give the command that matches the machine you inspected.

## Make the change once

- Search for every place the same behavior is defined before adding another one, covering compositor autostart lines, user systemd units, desktop autostart entries and shell startup files. Duplicate autostart entries are how a second dock or panel appears after reboot.

- Match dock and launcher entries to the app id the running window actually reports, not only to the desktop file name. A mismatch gives duplicate icons, unpinned running apps and clicks that launch a second copy instead of focusing the first.

- Check that flatpak and other packaged apps export a desktop entry the launcher can see before debugging the launcher itself.

- Treat file dialogs as their own surface. A themed file manager does not theme the GTK or Qt portal dialog other apps open, so check the portal and toolkit theme separately.

- Apply workspace rules and focus behavior together. An app assigned to another workspace should also take the user there when they launch it, unless they asked to stay put.

- Keep each menu and panel dismissible by clicking away, and test that path rather than assuming a close button is enough.

- Place overlays such as a volume bar at the conventional position for that surface, usually lower center rather than exact screen center, unless the user asked for a specific spot.

- Check display protocol support before installing an autoclicker or input tool on a Wayland desktop, since X11-only clickers open fine and then click nothing in native Wayland apps. Prefer a Wayland-native route such as ydotool, and choose its toggle key against the compositor's existing binds so the toggle does not collide with fullscreen or another shortcut. Verify clicks land inside the target app, not only that the tool toggles.

- Build a voice or assistant daemon to reply in the language the user spoke, and give destructive intents such as shutdown a confirm and cancel path.

## Diagnose performance from measurement

- Measure per-process CPU and memory over an interval at the state the user complains about, such as idle after boot, instead of blaming the usual heavy apps. Animated wallpapers, launchers and overlays can out-consume the browser, and a tab-sleeping extension means sleeping tabs should not be counted as active load.

- Separate the fixes and report each one honestly. Pausing a wallpaper can solve CPU while memory stays high, so call a half-finished optimization half done and keep digging only with the user's agreement about what may be closed.

- Verify a wallpaper or overlay pause in the exact condition that failed, such as a focused window on the same workspace and output, a fullscreen app, and an empty desktop where it should resume. A pause rule that triggers on coverage may not trigger on focus, and the user will find that difference first.

- Recheck after a fresh boot once autostart staggering or service changes are in, and give the settled numbers rather than the spike during login. Closing apps by hand proves nothing about the next boot.

- When a compositor or game crashes, read the logs for GPU memory exhaustion before blaming the app alone. Trim blur, wallpaper, overlays and background launchers to restore video memory headroom, then verify by relaunching the app that crashed, not only by the desktop coming back.

## Set up game mods and launchers

- Verify compatibility before offering or installing a mod. Check the exact launcher or registry, game version, mod loader, dependencies and whether the mod is current, outdated or only available as a separate fork. A registry listing proves the name exists, not that it runs on the user's setup.

- Keep a new mod set small and launch it to the title screen or a throwaway world before calling it ready. Add mods in batches so a crash can be bisected, and explain briefly what each installed mod does when you hand the set over.

- Treat a fork, custom launcher build or downloaded setup program as code that will run on the user's machine. Say what it is and get an explicit go-ahead before running it, and leave an unapproved download unextracted and clearly named as not installed.

## Route audio effects end to end

- Verify the whole audio path before tuning an effect, including which sink is default, whether the playing stream actually routes through the effects chain, and which device the user is listening on. No setting change is audible on a phone while the effect runs on the PC.

- Start gain and bass enhancement conservatively and raise it in small steps at low volume. A preset amount that looks reasonable in a slider can be painful distortion once routing finally works.

- Check whether closing the effects app kills its processing service, and run it as a background service or bind a toggle that restarts it when it does. Tell the user which action stops the effect before they discover it by closing a window.

- Confirm speaker and microphone switching moves running streams, and note when switching output bypasses the effects chain until the default sink returns to it.

## Set up an Android emulator honestly

- Name what the emulator can and cannot do before installing it for a specific app. An uncertified device can fail Play Integrity, so banking, some social logins and Google sign-in may be blocked however cleanly the app installs.

- Expect the network, architecture and graphics layers to each need work, such as fake Wi-Fi for apps that demand it while traffic uses ethernet, NAT conflicts with container networking, ARM translation for apps hidden from the store, and a software renderer when the GPU driver crashes video playback. Explain each layer in plain words when it appears.

- Verify the target app end to end, including sign-in, feed or story playback, and posting, not only installation. An app that installs and opens can still crash on the first reel or refuse the account.

- Warn before signing a valued account into an emulator that detects emulation, since the result can be a blocked login or a flagged account. Keep streaks and irreplaceable accounts on the real phone unless the user accepts that risk knowingly.

- Stop retrying a login the service has flagged as automated or uncertified, and say what would change the outcome, such as a cooldown, a different sign-in route that actually exists in the app, or using the phone. Repeated attempts deepen the block.

## Verify live, not from the config

- Treat a saved config, a reloaded service and a clean log as progress, not proof. The fix is done only when the behavior the user sees has been observed.

- Take a screenshot of the real desktop after visual changes and look at it yourself, checking icon identity, overlap, spacing, capitalization and anything duplicated.

- Measure pointer targets the user specified, such as a dock reveal strip of a couple of pixels, from the running geometry instead of trusting the number written in a stylesheet.

- Exercise the interaction when the machine allows it, and otherwise give the user one precise test with the exact key or click and what should happen. Label anything you could not observe as untested rather than fixed.

- Check the result again after the event that used to break it, such as a reboot, a fresh login, signing in to the app, or closing and reopening it from the dock. Autostart, shutdown, lock and login changes are only verified across that boundary.

- When the user reports the same bug again, inspect the running process and its loaded config before editing again. A second edit to a file nothing reads wastes their testing time.

- Launch an app the exact way the user launches it before calling it fixed. A binary that runs from a terminal can still fail from the app launcher menu through its desktop entry, environment, working directory or single instance handling, so test that desktop entry itself and read its Exec line when it fails.

- Verify temporary automations such as anti idle macros inside the target window, not from the script process. Input sent to an unfocused window or another workspace may never land, so use a short visible test interval the user can watch, then restore the real interval and tell them what it now is.

- Stop every temporary automation when its task ends or the user moves on, and confirm the process is gone. Never leave a macro, watcher or keep-awake loop running for the user to discover and ask about.

- Test a voice or assistant daemon end to end with the exact phrase the user said, in each language they use with it, and check the reply language matches. Verify destructive intents in a dry run that stops before the real action, since a matched intent in a log proves neither that the action ran nor that the reply was right.

## Report the result

- Say what you changed, what you verified live, and the one test still owed by the user, in that order and without claiming the untested part.

- Name any app you substituted, any command the user still needs to run with sudo, and any reboot needed before the change can be judged.

## Websites

- [ArchWiki](https://wiki.archlinux.org/) for package, service and desktop behavior when the machine runs Arch. Carry the exact package and error text into search, and verify the page matches the user's installed versions.

- [Hyprland Wiki](https://wiki.hypr.land/) for config syntax and window rules when the machine runs Hyprland. Verify option names against the version on the machine, since syntax changes between releases.

- Community desktop galleries such as r/unixporn for visual direction when the user asks for a richer look. Treat posts as inspiration and check that any config you borrow fits the user's compositor version.

## Alternatives for better results

- Ask the user for a photo or screenshot of the exact broken surface when remote capture cannot show it, instead of guessing from a description.

- Build a small list of candidate features from community setups and let the user pick, rather than adding many unrequested panels and widgets at once.

- Keep a running list of open desktop items with their verification state, so a fix reported broken twice gets a different approach instead of a repeat edit.

- Keep a short machine log in the config repo: date, symptom, root cause, files changed, and how the fix was verified. The next occurrence of the same symptom then starts from the previous root cause instead of a fresh guess, and a fix that regresses after an update is recognizable as a regression.

- After a compositor, panel or driver upgrade, re-run the small verification set that matters on that machine (autostart set, dock focus behavior, idle CPU and memory, audio routing) before the user discovers breakage mid-work. Upgrades are when config syntax and app ids quietly change.

## Failure handling

- A fix works from a terminal but not from the launcher: debug the desktop entry, environment, and app id, not the binary.
- The same bug is reported again: inspect the running process and its loaded config before editing anything else.
- A login or service is flagged as automated or uncertified: stop retrying and say what would change the outcome.

## Verification checklist

- [ ] Machine notes read and current state snapshot taken before changes.
- [ ] Duplicate definitions searched across autostart, systemd, and shell startup files.
- [ ] Result observed live: screenshot, measured geometry, or exercised interaction.
- [ ] Rechecked after the event that used to break it (reboot, login, reopen).
- [ ] Temporary automations stopped and confirmed gone when the task ends.

## Limitations

- Sudo installs are run by the user; passwords never travel over SSH or chat.
- Compositor, distro, and package details vary; verify versions on the machine.
- Anything not observed is labelled untested, not fixed.

## Requirements

SSH access to the user's own Linux machine, its config files/repo, and the user available to run sudo installs themselves. Desktop, compositor, and package details vary by distro - verify on the machine.

## Example

See [examples/example.md](examples/example.md) for a worked example: the exact user prompt, step-by-step expected run, a sample report with illustrative numbers, a QA checklist, and the common anti-pattern to avoid.
