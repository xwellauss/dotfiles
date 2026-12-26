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

stow -v -t ~ zsh nvim niri sway swaylock kitty alacritty ghostty sioyek zed waybar rofi swaync wpaperd yazi
```

### Packages Used
```
niri
waybar
nmcli
nm-connection-editor
sway
swaync
swaylock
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
