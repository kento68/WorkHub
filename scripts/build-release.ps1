param(
    [Parameter(Mandatory=$true)][string]$TomcatHome,
    [Parameter(Mandatory=$true)][string]$MysqlJar
)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent $PSScriptRoot
$workspaceRoot=Split-Path -Parent $projectRoot
$delivery=Join-Path $workspaceRoot 'delivery'

# 通常版のコンパイル結果からTomcat版を生成する。各配布物で別々にコンパイルしない。
& (Join-Path $PSScriptRoot 'build-tomcat.ps1') -TomcatHome $TomcatHome -MysqlJar $MysqlJar

# 通常版の配布対象を固定し、作業フォルダーや削除済みのテストコードを含めない。
$sourcePaths=@('src','db','scripts','.settings','.gitignore','pom.xml','README.md','プロジェクト登録一覧.txt') |
    ForEach-Object { Join-Path $projectRoot $_ }
Compress-Archive -LiteralPath $sourcePaths -DestinationPath (Join-Path $delivery 'WorkHub-project.zip') -Force
Copy-Item -LiteralPath (Join-Path $projectRoot 'target\WorkHub.war') -Destination (Join-Path $delivery 'WorkHub.war') -Force

# 共通素材はWebアプリ内の原本から取り出す。開発用ツールはZIPへだけ追加する。
# 生成先は毎回作り直し、以前の素材や不要ファイルを配布物へ残さない。
$kitStage=Join-Path $projectRoot 'target\kakuichi-robo'
$expectedStage=[IO.Path]::GetFullPath((Join-Path $projectRoot 'target\kakuichi-robo'))
if(Test-Path -LiteralPath $kitStage){
    if([IO.Path]::GetFullPath($kitStage) -ne $expectedStage -or
            (Get-Item -LiteralPath $kitStage).Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)){
        throw '共通素材の生成先が不正です。'
    }
    Remove-Item -LiteralPath $expectedStage -Recurse -Force
}
Copy-Item -LiteralPath (Join-Path $projectRoot 'src\main\webapp\kakuichi-robo') -Destination $kitStage -Recurse
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'robo') -Destination (Join-Path $kitStage 'scripts') -Recurse
Compress-Archive -LiteralPath $kitStage -DestinationPath (Join-Path $delivery 'kakuichi-robo.zip') -Force
Write-Output '通常版・Tomcat版・共通素材を同じ原本から配布しました。'
