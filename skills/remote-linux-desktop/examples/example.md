# Example: Duplicate Dock Icons and High Idle CPU Over SSH

> Illustrative example only. Machine details, process names, percentages,
> and timings below are invented to show the shape of a good run. Verify
> package names, config syntax, and option names against the versions
> actually installed on the user's machine.

## Scenario

A user administers their own Linux desktop (example: Arch, a Wayland
compositor, a dock and a panel) over SSH from another machine. After a
reboot they see two dock icons for the same app, clicking the pinned icon
launches a second copy instead of focusing the running one, and idle CPU
sits far higher than it used to. They keep their configs in a repo on the
machine with a sync script. The assistant must fix this remotely, never
handle the sudo password, and prove the fix live - including across a fresh
login - instead of declaring victory from a config file.

## Exact prompt the user gives the agent

```text
SSH into my desktop and fix two things. Since the last reboot my dock shows
two icons for my browser and clicking the pinned one opens a second copy
instead of focusing the window I already have. Also idle CPU is way higher
than it used to be even with nothing open. My configs live in a repo on the
machine with a sync script; snapshot before you change anything. Do not
ask me for my sudo password; if something needs installing, give me the
exact command and I will run it. Tell me what you verified live and what
still needs my eyes.
```

## Step-by-step expected run

1. **Read the machine's own notes first.** Open the config repo and any
   machine notes; work in the live config locations they point to instead
   of inventing new ones. Check what is actually running: compositor/window
   manager, session type, panel and dock processes, and which config files
   those processes loaded.
2. **Snapshot before changing anything.** Run the repo's snapshot/sync step
   and back up each file about to change in a way the user can restore.
   Note the exact app the user named; say so before substituting any near
   equivalent.
3. **Measure performance at the complained-about state.** Per-process CPU
   and memory over an interval at idle after boot, not a single snapshot
   and not blaming the usual heavy apps. Example finding shape: an animated
   wallpaper process at 38% CPU and a launcher overlay at 12%, while the
   browser's sleeping tabs account for almost nothing. Separate the fixes
   and report each honestly - pausing the wallpaper may solve CPU while
   memory stays high; call a half-finished optimization half done.
4. **Hunt duplicate definitions before adding anything.** For the duplicate
   icon and any duplicate autostart, search every place the behavior is
   defined: compositor autostart lines, user systemd units, desktop
   autostart entries, shell startup files. Duplicate entries are how a
   second dock/panel/icon appears after reboot.
5. **Match the dock entry to the real app id.** Compare the pinned entry
   against the app id the running window actually reports, not only the
   desktop file name; a mismatch gives duplicate icons and clicks that
   launch a second copy. Check packaged (for example flatpak) apps export a
   desktop entry the launcher can see before debugging the launcher itself.
6. **Check package state before handing over any install command.**
   Configured repositories, whether their databases exist, whether named
   packages resolve. On a rolling release, refreshing databases belongs
   with a full upgrade, not a partial one - give the command that matches
   the inspected machine. Never pipe, store, or repeat a sudo password
   over SSH, even if offered; the user runs the exact command, the
   assistant continues with non-sudo parts and resumes on confirmation.
7. **Make each change once, in the live config.** Fix the app-id match,
   remove the duplicate autostart entry, add the wallpaper pause rule.
   Keep menus/panels dismissible by clicking away; place overlays at the
   conventional position for the surface unless told otherwise.
8. **Verify live, not from the config.** A saved config, reloaded service,
   and clean log are progress, not proof. Screenshot the real desktop and
   look at it: icon identity, overlap, spacing, capitalization, duplicates.
   Exercise the interaction: click the pinned icon and confirm it focuses
   the existing window; measure any pointer target the user specified (for
   example a dock reveal strip of a couple of pixels) from running
   geometry, not the stylesheet number.
9. **Verify the pause rule in the exact failing conditions.** Focused window
   on the same workspace/output, a fullscreen app, and an empty desktop
   where the wallpaper should resume. A coverage-based pause may not
   trigger on focus, and the user will find that difference first.
10. **Recheck across the boundary that broke it.** Fresh login/reboot, then
    settled idle numbers rather than the login spike. Closing apps by hand
    proves nothing about the next boot. Launch the app the exact way the
    user launches it (dock/desktop entry, with its Exec line, environment,
    and single-instance handling), not only from a terminal.
11. **Clean up temporary automation.** Stop every macro/watcher/keep-awake
    loop the task created and confirm the process is gone.
12. **Report in order.** What changed, what was verified live, the one test
    still owed by the user. Name any substituted app, any sudo command
    still to run, and any reboot needed before the change can be judged.
    Label anything unobserved as untested, not fixed.

## Sample deliverable / report (example numbers)

```text
Changed (snapshot taken first via your sync script; backups beside each
edited file):
1. Dock duplicate: the pinned entry pointed at a desktop file whose app id
   did not match the running window's app id, so the dock showed the pin
   plus the running app as separate icons and clicks launched a second
   copy. Pin now matches the reported app id; duplicate autostart entry
   for the dock (found in both compositor autostart and a user systemd
   unit) removed, keeping the systemd one.
2. Idle CPU: measured over 60s at idle after boot (example figures):
   animated wallpaper 38% CPU, launcher overlay 12%, everything else <2%
   each; browser sleeping tabs were not the problem. Wallpaper now pauses
   when a window is focused on its workspace/output and in fullscreen, and
   resumes on an empty desktop.

Verified live:
- Screenshot after the fix: one browser icon, no duplicates, spacing and
  labels correct.
- Clicking the pinned icon focuses the existing window (tested twice).
- Pause rule tested in all three states: focused window, fullscreen app,
  empty desktop (resumes).
- After a fresh login: single dock, settled idle CPU example 4-6% total
  (was example 55%+), measured after the login spike passed.
- No temporary processes left running.

Still owed by you: one normal reboot when convenient, then confirm the
single icon and low idle hold; I verified across a fresh login, not a
cold boot. No sudo commands outstanding; nothing was substituted.
Memory use is unchanged (example 3.1 GB at idle) - that half is not fixed;
say the word if you want me to dig into it next.
```

## QA / verification checklist

- [ ] Machine notes/config repo read; live config locations used; running compositor, session, panel/dock processes and their loaded configs checked.
- [ ] Snapshot/backup taken before edits, restorable by the user.
- [ ] Exact named app installed/launched, or substitution announced before it happened.
- [ ] No sudo password piped, stored, or repeated; install commands checked against repo/database/package state and given to the user to run.
- [ ] Every definition site searched (compositor autostart, systemd user units, desktop autostart, shell startup) before adding/removing behavior.
- [ ] Dock/launcher entries matched to the running window's reported app id; packaged apps' exported desktop entries checked.
- [ ] Performance measured per-process over an interval at the complained-about state; fixes reported separately and honestly (half done called half done).
- [ ] Screenshot of the real desktop inspected by the agent after visual changes.
- [ ] Interaction exercised the user's way (dock click focuses, click-away dismisses, specified pointer targets measured from running geometry).
- [ ] Edge conditions tested exactly (focus vs. coverage, fullscreen, empty desktop; file-dialog/portal theming treated as its own surface).
- [ ] Result rechecked after reboot/fresh login with settled numbers; app launched via its desktop entry, not only a terminal.
- [ ] Temporary automations stopped and confirmed gone; report separates changed / verified live / still owed, with untested parts labeled.

## Common failure / anti-pattern

**"Config saved, should be fixed."** The agent edits a file, reloads a
service, sees a clean log, and reports success - but the running dock never
read that file, the duplicate autostart in a second location recreates the
icon at next login, and the wallpaper pause triggers on coverage but not on
the focused-window case the user actually hits. The user becomes the tester
and reports the same bug twice. The fix is verifying from the user's seat:
running process and loaded config first, screenshot and real clicks, the
exact failing condition, and a recheck across reboot/login with settled
measurements. Related anti-patterns: accepting a sudo password over SSH;
installing an X11-only autoclicker on Wayland that opens fine and clicks
nothing; blaming the browser for idle load an animated wallpaper caused;
substituting a near-equivalent app without saying so; leaving a watcher
loop running for the user to discover.
