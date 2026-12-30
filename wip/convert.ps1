# The whole run on one tree: convert, format, wrap what the format made too long.
param([string]$Tree, [string]$Scripts)  # $Scripts: the folder of python.exe and ruff.exe
$py="$Scripts\python.exe"; $ruff="$Scripts\ruff.exe"; $c=$PSScriptRoot
$out=& $py -X utf8 "$c\to_render.py" (Get-ChildItem "$Tree\src\ux_components\*.py").FullName; $out
$done=$out | Select-String "^done (\w+)" | %{ "$Tree\src\ux_components\$($_.Matches[0].Groups[1].Value).py" }
& $ruff format --no-cache --line-length 120 $done | Select-Object -Last 1
& $py -X utf8 "$c\to_render.py" --wrap $done
& $py -X utf8 "$c\to_render.py" --tidy $done
& $ruff format --no-cache --line-length 120 $done | Select-Object -Last 1
& $ruff check --no-cache --select E9,F "$Tree\src" --output-format concise | Select-Object -Last 5
Select-String -Path $done -Pattern '^.{121,}' | %{ "$($_.Filename):$($_.LineNumber) $($_.Line.Trim().Substring(0,70))" }