# Exports the 12 monthly tables of MIRAVAL.MDB (Access, Jet 4.0) to datos/anemometrico.csv.
# Requires Windows with the Jet OLEDB provider (32-bit PowerShell). Paths default to the repo layout.
param(
  [string]$Path = (Join-Path $PSScriptRoot '..\..\..\tesisedwin\tesis2\bases\MIRAVAL.MDB'),
  [string]$Out  = (Join-Path $PSScriptRoot '..\..\datos\anemometrico.csv')
)
$meses = 'Enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'
$c = New-Object -ComObject ADODB.Connection
$c.Open("Provider=Microsoft.Jet.OLEDB.4.0;Data Source=$Path;")
$sw = New-Object System.IO.StreamWriter($Out, $false, [System.Text.Encoding]::UTF8)
$sw.WriteLine('mes,id_codigo,fecha,hora,velocidad,temperatura,direccion')
$total = 0
foreach ($m in $meses) {
  $rs = New-Object -ComObject ADODB.Recordset
  try { $rs.Open("SELECT * FROM [$m]", $c, 1, 1) } catch { Write-Output "skip $m"; continue }
  $cols = @(); for ($i = 0; $i -lt $rs.Fields.Count; $i++) { $cols += $rs.Fields.Item($i).Name }
  $ml = $m.ToLower()
  while (-not $rs.EOF) {
    $vals = @()
    foreach ($cn in 'id_codigo','fecha','hora','velocidad','temperatura','direccion') {
      $v = ''
      if ($cols -contains $cn) { $v = $rs.Fields.Item($cn).Value }
      if ($null -eq $v) { $v = '' }
      $s = "$v"
      $s = $s.Replace(',', ';')
      $s = $s.Replace("`r", ' ').Replace("`n", ' ').Trim()
      $vals += $s
    }
    $sw.WriteLine($ml + ',' + ($vals -join ','))
    $total++
    $rs.MoveNext()
  }
  Write-Output "$ml : exportado ($($cols -join '|'))"
  $rs.Close()
}
$sw.Close(); $c.Close()
Write-Output "TOTAL filas: $total"
