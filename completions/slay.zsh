# Run compinit before sourcing this file. No Slay subprocess or filesystem scan.
_slay_complete() {
    _arguments \
        '--help[Show help]' '--version[Show the version]' \
        {-d,--directory}'[Choose the scan root]:directory:_directories' \
        {-p,--profiles}'[Choose profiles or list them without an argument]::profiles:' \
        '--config[Choose a configuration file]:file:_files' \
        '--hide-errors[Hide scan errors]' {-E,--exclude}'[Exclude matching paths]:patterns:' \
        '--full[Start from your home directory]' '--size-unit[Set displayed units]:unit:(auto mb gb)' \
        {-s,--sort}'[Order results]:order:(age path size)' \
        {-t,--targets}'[Find these directory names]:names:' \
        '--include-sensitive[Show sensitive matches]' '--no-ignore-default[Scan normally skipped folders]' \
        '--dry-run[Preview without removing anything]' '--json-stream[Stream matches as NDJSON]' \
        '--json[Print one JSON document]' '--no-size[Skip size calculation]' \
        '--no-age[Skip age calculation]' '--no-stats[Skip size and age]' \
        '--older-than[Only show projects older than this many days]:days:'
}
compdef _slay_complete slay
