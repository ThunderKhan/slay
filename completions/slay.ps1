# Dot-source in PowerShell. Do not execute Slay or evaluate command line text.
Register-ArgumentCompleter -Native -CommandName slay,slay.exe -ScriptBlock {
    param($wordToComplete, $commandAst, $cursorPosition)
    $word = [string]$wordToComplete
    $previous = ''
    foreach ($element in $commandAst.CommandElements) {
        if ($element.Extent.EndOffset -le ($cursorPosition - $word.Length)) {
            $previous = $element.Extent.Text
        }
    }
    $prefix = ''
    $equals = $word.IndexOf('=')
    if ($word.StartsWith('-') -and $equals -gt 0) {
        $previous = $word.Substring(0, $equals)
        $prefix = $previous + '='
        $word = $word.Substring($equals + 1)
    }
    $valueOptions = '-s','--sort','--size-unit','-d','--directory','--config','-p','--profiles','-t','--targets','-E','--exclude','--older-than'
    if (-not $prefix -and ($word.StartsWith('-') -or (-not $word -and $previous -cnotin $valueOptions))) {
        $choices = '--help --version --directory --profiles --config --hide-errors --exclude --full --size-unit --sort --targets --include-sensitive --no-ignore-default --dry-run --json-stream --json --no-size --no-age --no-stats --older-than'.Split(' ')
    } elseif ($previous -ceq '-s' -or $previous -ceq '--sort') {
        $choices = 'age', 'path', 'size'
    } elseif ($previous -ceq '--size-unit') {
        $choices = 'auto', 'mb', 'gb'
    } else {
        return
    }
    foreach ($choice in $choices) {
        if ($choice.StartsWith($word, [StringComparison]::Ordinal)) {
            [System.Management.Automation.CompletionResult]::new($prefix + $choice)
        }
    }
}
