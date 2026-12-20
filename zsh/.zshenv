export XDG_CONFIG_HOME="$HOME/.config"
export XDG_CACHE_HOME="$HOME/.cache"
export XDG_DATA_HOME="$HOME/.local/share"
export XDG_STATE_HOME="$HOME/.local/state"

export SSH_AUTH_SOCK="$XDG_RUNTIME_DIR/ssh-agent.socket"

export EDITOR="nvim"
export VISUAL="nvim"

export GPG_TTY=$(tty)


export JAVA_HOME="/usr/lib/jvm/java-25-openjdk"
export PATH=${PATH}:$JAVA_HOME/bin

export ANDROID_HOME="$HOME/.local/opt/AndroidSDK"
export ANDROID_SDK_ROOT="$ANDROID_HOME"
export ANDROID_NDK_HOME="$ANDROID_HOME/ndk/30.0.16248370"
export PATH="$PATH:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools"

export PATH="$HOME/.local/bin:$PATH"
# export PATH="$HOME/.local/opt/clipboard/bin:$PATH"
export PATH="$HOME/.local/opt/Digital-Logic-Sim:$PATH"
. "$HOME/.cargo/env"
