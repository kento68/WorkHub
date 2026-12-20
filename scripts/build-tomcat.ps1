param(
    [Parameter(Mandatory=$true)][string]$TomcatHome,
    [Parameter(Mandatory=$true)][string]$MysqlJar
)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent $PSScriptRoot
$workspaceRoot=Split-Path -Parent $projectRoot
$tomcatProject=Join-Path $workspaceRoot 'WorkHub_tomcat'
$delivery=Join-Path $workspaceRoot 'delivery'

# 元ソースから毎回コンパイルし、削除済みのクラスをTomcat版へ持ち込まない。
& (Join-Path $PSScriptRoot 'build-local.ps1') -TomcatHome $TomcatHome -MysqlJar $MysqlJar
if(Test-Path -LiteralPath $tomcatProject){
    # 削除対象をこのスクリプトが生成する専用フォルダーに限定する。
    $resolved=[IO.Path]::GetFullPath($tomcatProject)
    $expected=[IO.Path]::GetFullPath((Join-Path $workspaceRoot 'WorkHub_tomcat'))
    if($resolved -ne $expected -or (Get-Item -LiteralPath $resolved).Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)){
        throw 'Tomcat版の生成先が不正です。'
    }
    Remove-Item -LiteralPath $resolved -Recurse -Force
}
New-Item -ItemType Directory -Path $tomcatProject,$delivery -Force | Out-Null
Copy-Item -Path (Join-Path $projectRoot 'target\stage\*') -Destination $tomcatProject -Recurse -Force

# 既存Tomcat版と同様、Javaソースとコンパイル済みクラスをWEB-INF以下へ配置する。
Copy-Item -LiteralPath (Join-Path $projectRoot 'src\main\java') -Destination (Join-Path $tomcatProject 'WEB-INF\src') -Recurse
Copy-Item -LiteralPath (Join-Path $projectRoot 'db') -Destination (Join-Path $tomcatProject 'database') -Recurse
# 登録プロジェクトの説明・通常版/Tomcat版URLの一覧を、Tomcat版にも同梱する。
$catalogText=Join-Path $projectRoot 'プロジェクト登録一覧.txt'
if(Test-Path -LiteralPath $catalogText){
    Copy-Item -LiteralPath $catalogText -Destination (Join-Path $tomcatProject 'プロジェクト登録一覧.txt') -Force
}

New-Item -ItemType Directory -Path (Join-Path $tomcatProject '.settings') -Force | Out-Null
$utf8=[Text.UTF8Encoding]::new($false)
function Write-ProjectFile([string]$relative,[string]$contents){
    [IO.File]::WriteAllText((Join-Path $tomcatProject $relative),$contents,$utf8)
}
Write-ProjectFile '.project' @'
<?xml version="1.0" encoding="UTF-8"?>
<projectDescription>
    <name>WorkHub_tomcat</name>
    <comment>Tomcat9 / Java17のWorkHub</comment>
    <projects/>
    <buildSpec><buildCommand><name>org.eclipse.jdt.core.javabuilder</name><arguments/></buildCommand></buildSpec>
    <natures><nature>org.eclipse.jdt.core.javanature</nature><nature>net.sf.eclipse.tomcat.tomcatnature</nature></natures>
</projectDescription>
'@
Write-ProjectFile '.classpath' @'
<?xml version="1.0" encoding="UTF-8"?>
<classpath>
    <classpathentry kind="src" path="WEB-INF/src"/>
    <classpathentry kind="con" path="org.eclipse.jdt.launching.JRE_CONTAINER/org.eclipse.jdt.internal.debug.ui.launcher.StandardVMType/JavaSE-17"/>
    <classpathentry kind="var" path="TOMCAT_HOME/lib/servlet-api.jar"/>
    <classpathentry kind="output" path="WEB-INF/classes"/>
</classpath>
'@
# Java17のコンパイラー設定と整形設定を共有ファイルから一度だけ読み込む。
# here-string直後の追記では改行が欠けてsourceの値が連結されるため、区切りを明示して一括保存する。
$formatPreferences=(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'java-format.prefs') -Raw).TrimEnd([char[]]"`r`n")
$projectPreferences="eclipse.preferences.version=1" + [Environment]::NewLine `
    + $formatPreferences + [Environment]::NewLine
Write-ProjectFile '.settings\org.eclipse.jdt.core.prefs' $projectPreferences
Write-ProjectFile '.settings\org.eclipse.core.resources.prefs' @'
eclipse.preferences.version=1
encoding/<project>=UTF-8
'@
Write-ProjectFile '.tomcatplugin' @'
<?xml version="1.0" encoding="UTF-8"?>
<tomcatProjectProperties>
    <rootDir>/</rootDir><workDir>/work</workDir><exportSource>false</exportSource>
    <reloadable>true</reloadable><redirectLogger>false</redirectLogger><updateXml>true</updateXml>
    <warLocation>WorkHub_tomcat.war</warLocation><extraInfo/><mavenClasspath>false</mavenClasspath>
    <webPath>/WorkHub_tomcat</webPath>
</tomcatProjectProperties>
'@
# context.xmlは通常版からコピー済みの共通テンプレートを使用する。
# Tomcat版だけJVMプロパティ方式へ戻さず、配置先のcontext.xmlへ接続値を直接設定する。
# 配布物の認証情報は空欄のままとし、開発環境の設定を自動収集しない。
# 通常版・Tomcat版の利用手順は一つの原本から配布し、説明の二重管理を避ける。
Copy-Item -LiteralPath (Join-Path $projectRoot 'README.md') -Destination (Join-Path $tomcatProject 'README.md') -Force

# 実行資材は通常版と同一のため、コンパイル済みWARを再利用する。
# ソース・Eclipse設定・DB構築SQLはstageに含まれず、実行用WARにも入らない。
Copy-Item -LiteralPath (Join-Path $projectRoot 'target\WorkHub.war') -Destination (Join-Path $delivery 'WorkHub_tomcat.war') -Force
Compress-Archive -Path $tomcatProject -DestinationPath (Join-Path $delivery 'WorkHub_tomcat-project.zip') -Force
Write-Output 'WorkHub_tomcatプロジェクト・ZIP・WARを作成しました。'
