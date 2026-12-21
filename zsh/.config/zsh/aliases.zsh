alias less='less -r'                          # raw control characters
alias whence='type -a'                        # where, of a sort
alias grep='grep --color'                     # show differences in colour
alias egrep='egrep --color=auto'              # show differences in colour
alias fgrep='fgrep --color=auto'              # show differences in colour

# Yazi
# function y() {
# 	local tmp cwd; tmp="$(mktemp -t "yazi-cwd.XXXXXX")"
# 	command yazi "$@" --cwd-file="$tmp"
# 	IFS= read -r -d '' cwd < "$tmp"
# 	[ "$cwd" != "$PWD" ] && [ -d "$cwd" ] && builtin cd -- "$cwd" || builtin true
# 	command rm -f -- "$tmp"
# }

alias emsdk_env="source ~/.local/opt/emsdk/emsdk_env.sh"

alias github_ssh="ssh-add ~/.ssh/id_ed25519"
alias iith_vpn_up="sudo wg-quick up wg0"
alias iith_vpn_down="sudo wg-quick down wg0"
alias iith_vpn_status="sudo wg show"


alias ls='ls --color=auto'                 # classify files in colour
alias dir='ls --color=auto --format=vertical'
alias vdir='ls --color=auto --format=long'
alias ll='ls -l'                              # long list
alias la='ls -A'                              # all but . and ..
alias l='ls -CF'                              #
