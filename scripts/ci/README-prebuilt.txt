A7800, built from https://github.com/jasonfrowe/a7800 by its GitHub workflow.

  Linux      sudo apt install libsdl2-2.0-0 libsdl2-ttf-2.0-0 libfontconfig1 libgl1
             ./mame64 a7800 -window -cart game.a78
  Windows    mame64 a7800 -window -cart game.a78
  Mac        xattr -dr com.apple.quarantine .
             ./mame64 a7800 -window -cart game.a78

Run these in this folder. The Mac's first line is needed once: the program isn't
signed with an Apple developer certificate, so macOS won't open it otherwise.

The arrow keys are the joystick, and left Ctrl and left Alt its buttons. Tab opens
the menu, and Esc quits. No BIOS file is needed. README.md has the rest.
