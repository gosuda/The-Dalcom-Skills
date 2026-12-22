function Install-DstackSkills {
    $ErrorActionPreference = 'Stop'
    Set-StrictMode -Version Latest
    $ProgressPreference = 'SilentlyContinue'

    $repository = 'gosuda/The-Dalcom-Skills'
    $marketplace = 'dstack'
    $supportedAgents = @('claude', 'codex', 'omp', 'grok', 'agy', 'hermes', 'devin')

    function Find-Agent([string]$Agent) {
        Get-Command $Agent -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    }

    function Invoke-Agent([string]$Agent, [string[]]$Arguments) {
        Write-Host "+ $Agent $($Arguments -join ' ')"
        & (Find-Agent $Agent).Source @Arguments
        if ($LASTEXITCODE -ne 0) {
            throw "$Agent exited with status $LASTEXITCODE"
        }
    }

    function Add-Marketplace([string]$Agent) {
        Write-Host "+ $Agent plugin marketplace add $repository"
        try {
            & (Find-Agent $Agent).Source plugin marketplace add $repository *> $null
        } catch {
            $null = $_
        }
    }

    function Install-GrokPlugin([string]$Plugin) {
        $listing = ''
        try {
            $listing = (& (Find-Agent 'grok').Source plugin list 2> $null) -join "`n"
        } catch {
            $null = $_
        }
        if ($listing.Contains(": $Plugin [git: https://github.com/$repository]")) {
            Invoke-Agent grok @('plugin', 'update', $Plugin)
        } else {
            Invoke-Agent grok @('plugin', 'install', "$repository#plugins/$Plugin", '--trust')
        }
    }

    function Install-Plugin([string]$Agent, [string]$Plugin) {
        switch ($Agent) {
            'claude' { Invoke-Agent claude @('plugin', 'install', "$Plugin@$marketplace") }
            'codex' { Invoke-Agent codex @('plugin', 'add', "$Plugin@$marketplace") }
            'omp' { Invoke-Agent omp @('plugin', 'install', '--force', "$Plugin@$marketplace") }
            'grok' { Install-GrokPlugin $Plugin }
            'agy' { Invoke-Agent agy @('plugin', 'install', "https://github.com/$repository/tree/main/plugins/$Plugin") }
            'hermes' {
                if ($Plugin -eq 'dstack-native') {
                    throw 'skipped: Hermes cannot install dstack-native as a plugin. Use gh skill install for individual skills.'
                }
                Invoke-Agent hermes @('plugins', 'install', "$repository/plugins/$Plugin", '--enable', '--force')
            }
            'devin' { Invoke-Agent devin @('plugins', 'install', "$repository#plugins/$Plugin", '--yes') }
        }
    }

    $requestedPlugins = if ($env:DSTACK_PLUGINS) { $env:DSTACK_PLUGINS } else { 'dstack-core dstack-code' }
    $plugins = @($requestedPlugins -split '[,\s]+' | Where-Object { $_ })
    foreach ($plugin in $plugins) {
        if ($plugin -notmatch '^[a-z0-9-]+$') {
            throw "invalid plugin name '$plugin'"
        }
    }

    if ($env:DSTACK_AGENTS) {
        $agents = @($env:DSTACK_AGENTS -split '[,\s]+' | Where-Object { $_ })
        foreach ($agent in $agents) {
            if ($supportedAgents -notcontains $agent) {
                throw "unsupported agent '$agent'; choose from $($supportedAgents -join ' ')"
            }
            if (-not (Find-Agent $agent)) {
                throw "agent '$agent' is not on PATH"
            }
        }
    } else {
        $agents = @($supportedAgents | Where-Object { Find-Agent $_ })
    }
    if ($agents.Count -eq 0) {
        throw "no supported agent found on PATH; install one of: $($supportedAgents -join ' ')"
    }

    $failures = 0
    foreach ($agent in $agents) {
        Write-Host "`n== $agent"
        if (@('claude', 'codex', 'omp') -contains $agent) {
            Add-Marketplace $agent
        }
        foreach ($plugin in $plugins) {
            try {
                Install-Plugin $agent $plugin
            } catch {
                $failures++
                Write-Host "failed: $agent plugin ${plugin}: $($_.Exception.Message)"
            }
        }
    }

    Write-Host ''
    if ($failures -gt 0) {
        throw "$failures plugin install(s) failed"
    }
    Write-Host "Installed $($plugins -join ' ') for: $($agents -join ' ')"
    Write-Host "Cursor and Kimi Code need manual steps: see https://github.com/$repository#installation"
}

Install-DstackSkills
