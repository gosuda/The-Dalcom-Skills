function Install-DstackSkills {
    $ErrorActionPreference = 'Stop'
    Set-StrictMode -Version Latest
    $ProgressPreference = 'SilentlyContinue'

    $repository = 'gosuda/The-Dalcom-Skills'
    $marketplace = 'dstack'
    $supportedAgents = @('claude', 'codex', 'omp', 'grok', 'agy', 'hermes', 'devin')
    $hermesUnavailablePlugins = @('dstack-native')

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
            'hermes' { Invoke-Agent hermes @('plugins', 'install', "$repository/plugins/$Plugin", '--enable', '--force') }
            'devin' { Invoke-Agent devin @('plugins', 'install', "$repository#plugins/$Plugin", '--yes') }
        }
    }

    function Test-PluginName([string]$Plugin) {
        $Plugin.Length -le 64 -and
            -not $Plugin.Contains('--') -and
            $Plugin -cmatch '\A[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\z'
    }

    function Split-UniqueTokens([string]$Raw) {
        $seen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
        $result = [System.Collections.Generic.List[string]]::new()
        foreach ($token in ($Raw -split '[,\s]+')) {
            if ($token -and $seen.Add($token)) {
                $result.Add($token)
            }
        }
        return $result.ToArray()
    }

    $requestedPlugins = if (Test-Path Env:DSTACK_PLUGINS) { $env:DSTACK_PLUGINS } else { 'dstack-core dstack-code' }
    $plugins = @(Split-UniqueTokens $requestedPlugins)
    if ($plugins.Count -eq 0) {
        throw 'no plugins selected'
    }
    foreach ($plugin in $plugins) {
        if (-not (Test-PluginName $plugin)) {
            throw "invalid plugin name '$plugin'"
        }
    }

    if (Test-Path Env:DSTACK_AGENTS) {
        $agents = @(Split-UniqueTokens $env:DSTACK_AGENTS)
        if ($agents.Count -eq 0) {
            throw 'no agents selected'
        }
        foreach ($agent in $agents) {
            if ($supportedAgents -cnotcontains $agent) {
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
    $installedAgents = [System.Collections.Generic.List[string]]::new()
    $skippedNotes = [System.Collections.Generic.List[string]]::new()
    foreach ($agent in $agents) {
        Write-Host "`n== $agent"
        if (@('claude', 'codex', 'omp') -contains $agent) {
            Add-Marketplace $agent
        }
        $agentInstalled = [System.Collections.Generic.List[string]]::new()
        foreach ($plugin in $plugins) {
            if ($agent -eq 'hermes' -and $hermesUnavailablePlugins -ccontains $plugin) {
                Write-Host "skipped: $agent plugin $plugin (unavailable in Hermes; use gh skill install $repository plugins/$plugin/skills/<skill> --agent <agent> --scope user)"
                $skippedNotes.Add("${agent}:$plugin")
                continue
            }
            try {
                Install-Plugin $agent $plugin
                $agentInstalled.Add($plugin)
            } catch {
                $failures++
                Write-Host "failed: $agent plugin ${plugin}: $($_.Exception.Message)"
            }
        }
        if ($agentInstalled.Count -gt 0) {
            $installedAgents.Add("$agent ($($agentInstalled -join ' '))")
        }
    }

    Write-Host ''
    if ($failures -gt 0) {
        throw "$failures plugin install(s) failed"
    }
    if ($skippedNotes.Count -eq 0) {
        Write-Host "Installed $($plugins -join ' ') for: $($agents -join ' ')"
    } else {
        if ($installedAgents.Count -gt 0) {
            Write-Host "Installed: $($installedAgents -join '; ')"
        } else {
            Write-Host 'Installed: none'
        }
        Write-Host "Skipped (unavailable for target agent): $($skippedNotes -join ' ')"
    }
    Write-Host "Cursor and Kimi Code need manual steps: see https://github.com/$repository#installation"
}

Install-DstackSkills
