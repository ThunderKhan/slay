# Source this file in Bash. Completion never starts Slay.
_slay_complete() {
    local cur="${COMP_WORDS[COMP_CWORD]}" prev= candidate words
    local prefix= attached=0 paths= wants_value=0
    COMPREPLY=()
    if (( COMP_CWORD > 0 )); then prev=${COMP_WORDS[COMP_CWORD-1]}; fi

    # Readline normally splits on '='; a customized COMP_WORDBREAKS may not.
    if [[ $prev == = && $COMP_CWORD -ge 2 ]]; then
        prev=${COMP_WORDS[COMP_CWORD-2]}
        attached=1
    elif [[ $cur == = ]]; then
        cur=
        attached=1
    elif [[ $cur == --*=* || $cur == -?=* ]]; then
        prev=${cur%%=*}
        prefix=$prev=
        cur=${cur#*=}
        attached=1
    fi
    case $prev in
        -s|--sort|--size-unit|-d|--directory|--config|-p|--profiles|-t|--targets|-E|--exclude|--older-than) wants_value=1 ;;
    esac
    if [[ $attached == 0 && ( $cur == -* || ( -z $cur && $wants_value == 0 ) ) ]]; then
        words='--help --version --directory --profiles --config --hide-errors --exclude --full --size-unit --sort --targets --include-sensitive --no-ignore-default --dry-run --json-stream --json --no-size --no-age --no-stats --older-than'
    else
        case $prev in
            -s|--sort) words='age path size' ;;
            --size-unit) words='auto mb gb' ;;
            -d|--directory|--config)
                # Literal prefix, one array entry per path even with whitespace.
                # Let Readline quote the resulting names. No command substitution.
                for paths in "$cur"*; do
                    [[ -e $paths ]] || continue
                    [[ $prev == --config || -d $paths ]] || continue
                    COMPREPLY+=("$prefix$paths")
                done
                return ;;
            *) return ;;
        esac
    fi
    # Candidates are fixed words, not evaluated user input.
    for candidate in $words; do
        if [[ $candidate == "$cur"* ]]; then COMPREPLY+=("$prefix$candidate"); fi
    done
}
complete -o filenames -F _slay_complete slay
