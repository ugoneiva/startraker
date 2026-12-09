# Startraker: padrões do fish (o usuário pode sobrescrever em ~/.config/fish/config.fish)
if status is-interactive
    set -g fish_greeting ""
    if command -q starship
        set -q STARSHIP_CONFIG; or test -f ~/.config/starship.toml; or set -gx STARSHIP_CONFIG /usr/share/startraker/starship.toml
        starship init fish | source
    end
    command -q zoxide; and zoxide init fish | source
    if command -q eza
        alias ls 'eza --group-directories-first'
        alias ll 'eza -l --git --group-directories-first'
        alias la 'eza -la --git --group-directories-first'
    end
    command -q bat; and alias cat 'bat --paging=never --style=plain'
    # ferramentas de desenvolvimento: só ligam se estiverem instaladas (Startraker Central → Desenvolvimento)
    command -q fzf; and fzf --fish | source
    command -q mise; and mise activate fish | source
    command -q direnv; and direnv hook fish | source
    command -q atuin; and atuin init fish --disable-up-arrow | source
end
