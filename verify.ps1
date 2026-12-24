param([Parameter(Mandatory)][string]$Extracted)
$ErrorActionPreference='Stop'
$schemas=[System.Xml.Schema.XmlSchemaSet]::new()
$schemas.XmlResolver=[System.Xml.XmlUrlResolver]::new()
[void]$schemas.Add($null,(Resolve-Path "$Extracted/libraries/aiscripts.xsd").Path)
$schemas.Compile()
$total=0
foreach($f in Get-ChildItem "$PSScriptRoot/renab_al_subsystem_compat/aiscripts/*.xml"){
 $doc=[xml]::new()
 $doc.Load((Resolve-Path "$Extracted/aiscripts/$($f.Name)").Path)
 $d=[xml](Get-Content -LiteralPath $f.FullName -Raw)
 $doc.Schemas=$schemas
 $errors=[Collections.Generic.List[string]]::new()
 $listener=[System.Xml.Schema.ValidationEventHandler]{param($sender,$evt) $errors.Add($evt.Message)}
 $doc.Validate($listener)
 $before=$errors.ToArray()
 $errors.Clear()
 $damage=$doc.SelectNodes('//apply_attackstrength').Count
 foreach($op in $d.diff.ChildNodes){
  $matched=$doc.SelectNodes($op.sel)
  if($matched.Count -ne 1){throw "Selector mismatch $($op.sel)"}
  $node=$matched[0]
  if($op.LocalName -eq 'replace'){
    if($node.LocalName -notin 'target','preferredtarget'){throw 'Unexpected attribute'}
    $node.Value=$op.InnerText
  }else{
    $ref=if($op.pos -eq 'after'){$node.NextSibling}else{$node}
    foreach($child in $op.ChildNodes){
      $item=$doc.ImportNode($child,$true)
    if($op.pos -eq 'prepend'){[void]$node.PrependChild($item)}
    elseif($op.pos){[void]$node.ParentNode.InsertBefore($item,$ref)}else{[void]$node.AppendChild($item)}
    }
  }
  $total++
 }
 if($doc.SelectNodes('//apply_attackstrength').Count -ne $damage){throw 'Damage call count'}
 $doc.Validate($listener)
 if(($errors -join "`n") -cne ($before -join "`n")){throw "Changed diagnostics $($errors -join ' ')"}
 "PASS $($f.Name), unchanged native diagnostics $($before.Count)"
}
if($total -ne 16){throw 'Patch count'}
"Verified $total selectors"
