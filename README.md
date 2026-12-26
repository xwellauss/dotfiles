# dotfiles
My Dotfiles ;)

### Setting Up
Recursively clone the repo.

Install `stow`

```bash
chmod +x ./themes/theme.py
chmod +x ./themes/wallpaper-menu.py
ln -sr ./themes/theme.py ~/.local/bin/theme
ln -sr ./themes/wallpaper-menu.py ~/.local/bin/wallpaper-menu

stow -v -t ~ zsh nvim niri swaylock kitty alacritty ghostty sioyek zed waybar rofi swaync wpaperd yazi fonts

fc-cache -f ~/.local/share/fonts
```

### Packages Used
```
niri
waybar
nmcli
nm-connection-editor
sway
swaync
swayidle
swaylock-effects
wpaperd
blueman-manager
neovim
zsh
stow
kitty
rofi
yazi
python
```

Fonts used are in `fonts/` along with their respective licenses.
