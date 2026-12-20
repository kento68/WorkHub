param(
    [string]$TomcatHome,
    [string]$MysqlJar
)
$ErrorActionPreference = 'Stop'
# 原本はこのWorkHubプロジェクトだけ。配布用WARは必ずクリーンビルドする。
$root = Split-Path -Parent $PSScriptRoot
$target = Join-Path $root 'target'
if (-not $TomcatHome -and -not $MysqlJar) {
    Push-Location $root
    try { & mvn clean package; if ($LASTEXITCODE -ne 0) { throw 'Mavenビルド失敗' } }
    finally { Pop-Location }
} else {
    # Mavenのない環境ではTomcat9のServlet APIとConnector/Jを明示指定する。
    if (-not $TomcatHome -or -not $MysqlJar) { throw 'TomcatHomeとMysqlJarの両方が必要です。' }
    $stage = Join-Path $target 'stage'
    if (Test-Path -LiteralPath $target) {
        if ((Get-Item -LiteralPath $target).Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)) { throw 'targetがリンクです。' }
    }
    if (Test-Path -LiteralPath $stage) {
        if ((Get-Item -LiteralPath $stage).Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)) { throw 'stageがリンクです。' }
        Remove-Item -LiteralPath $stage -Recurse -Force
    }
    $classes = Join-Path $stage 'WEB-INF\classes'
    $lib = Join-Path $stage 'WEB-INF\lib'
    New-Item -ItemType Directory -Force -Path $classes,$lib | Out-Null
    Copy-Item -Path (Join-Path $root 'src\main\webapp\*') -Destination $stage -Recurse -Force
    Copy-Item -LiteralPath $MysqlJar -Destination (Join-Path $lib 'mysql-connector-j-8.2.0.jar') -Force
    $sources = Get-ChildItem -LiteralPath (Join-Path $root 'src\main\java') -Recurse -Filter '*.java' | ForEach-Object FullName
    & javac --release 17 -encoding UTF-8 -cp (Join-Path $TomcatHome 'lib\servlet-api.jar') -d $classes $sources
    if ($LASTEXITCODE -ne 0) { throw 'Javaコンパイル失敗' }
    & jar --create --file (Join-Path $target 'WorkHub.war') -C $stage .
    if ($LASTEXITCODE -ne 0) { throw 'WAR生成失敗' }
}
# コンテキスト名で通常版/Tomcat版の起動先を切り替えるため、同じWARを別名で利用できる。
Write-Output "生成済み: $target\WorkHub.war（Tomcat版は配置時にWorkHub_tomcat.warへ変更）"
