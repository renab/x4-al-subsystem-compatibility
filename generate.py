"""Generate only additive X4 8.00 compatibility hooks. No extracted game scripts required."""
from pathlib import Path
from xml.etree import ElementTree as ET
out=Path(__file__).resolve().parent/'renab_al_subsystem_compat/aiscripts'
out.mkdir(parents=True,exist_ok=True)
def save(name,text):
    doc=ET.fromstring('<diff>'+text+'</diff>')
    ET.indent(doc)
    (out/(name+'.xml')).write_bytes(ET.tostring(doc,encoding='utf-8',xml_declaration=True)+b'\n')

def free(target,actor='this.assignedcontrolled'):
    return 'not ('+' or '.join(f'@{actor}.{who}.{{{target}}} gt player.age' for who in
        ('pilot.$renabHold','pilot.$renabPrizes','commander.pilot.$renabPrizes','commander.commander.pilot.$renabPrizes'))+')'
owner="this.assignedcontrolled.isplayerowned and this.assignedcontrolled.order != @this.assignedcontrolled.pilot.$renabDryOrder and this.assignedcontrolled.order != @this.assignedcontrolled.pilot.$renabFocusJob"
def trace(event):
    return f"""<do_if value="@player.entity.$JFD_Trace == 1 and (not $racNext{event}? or player.age ge $racNext{event})">
        <debug_text text="'[RAC] {event} ship=%1 focus=%2'.[this.assignedcontrolled.idcode,@this.assignedcontrolled.pilot.$SubTargetPref]"/>
        <set_value name="$racNext{event}" exact="player.age + 8s"/>
      </do_if>"""

focus={'engines':('engine',''),'shields':('shieldgenerator',''),'weps_m':('turret','small medium'),'weps_l':('turret','large extralarge'),'missiles':('missileturret',''),'batteries':('weapon','weapon'),'disable':('engine missileturret turret shieldgenerator weapon','')}
def terms(prefix,names):return '['+','.join(prefix+'.'+v for v in names.split())+']'
def search(result,ship,near=False):
    # X4 8 accepts one connection tag at a time and rejects a null tag.
    common=f'name="{result}" object="{ship}" class="$racClasses" surfaceelement="true" integrated="false" checkoperational="true" invulnerable="false" indestructible="false" multiple="true"'
    if near:common+=' sortbydistanceto="this.ship"'
    return f"""<do_if value="$racTags">
      <create_list name="{result}"/>
      <do_for_each name="$racTag" in="$racTags">
        <find_object_component {common} tag="$racTag" append="true"/>
      </do_for_each>
    </do_if>
    <do_else>
      <find_object_component {common}/>
    </do_else>"""
mapping=''
for i,(name,(classes,tags)) in enumerate(focus.items()):
    node='do_elseif' if i else 'do_if'
    mapping+=f"""<{node} value="$racPref == '{name}'">
      <set_value name="$racClasses" exact="{terms('class',classes)}"/>
      <set_value name="$racTags" exact="{terms('tag',tags) if tags else 'null'}"/>
    </{node}>"""
# Build a separate transient candidate list from current native contacts only.
# Never add the preferred ship by ID after another extension has removed it.
start="//do_if[@value='$turretmodes.indexof.{weaponmode.attackenemies}'][set_turret_targets[@weaponmode='weaponmode.attackenemies']]"
missiles="//do_if[@value='$incomingmissiles.count and $turretmodes.indexof.{weaponmode.missiledefence}']"
attack="//set_turret_targets[@weaponmode='weaponmode.attackenemies' and @target='$targets.list']"
turrets=f"""
<add sel="{start}" pos="before">
  <set_value name="$racPref" exact="if {owner} then @this.assignedcontrolled.pilot.$SubTargetPref else null"/>
  <set_value name="$racClasses" exact="null"/>
  <set_value name="$racAim" exact="null"/>
  <do_if value="$racPref">
    {mapping}
    <do_if value="$racClasses and ($turretmodes.indexof.{{weaponmode.attackenemies}} or ($turretmodes.indexof.{{weaponmode.attackfighters}} and not $targets_fighters.count and not $incomingmissiles.count))">
      <create_list name="$racParts"/>
      <do_for_each name="$racShip" in="$targets_capital">
        <do_if value="@$racShip.isoperational and $racShip.isclass.ship and $targets.indexof.{{$racShip}} and {free('$racShip')}">
          {search('$racFound','$racShip')}
          <do_for_each name="$racPart" in="$racFound">
            <do_if value="@$racPart.isfunctional and $racPart.container == $racShip and not $racParts.indexof.{{$racPart}} and {free('$racPart')}">
              <append_to_list name="$racParts" exact="$racPart"/>
              <do_if value="not $racAim or $racShip == $preferredtarget">
                <set_value name="$racAim" exact="$racPart"/>
              </do_if>
            </do_if>
          </do_for_each>
        </do_if>
      </do_for_each>
      <do_if value="$racAim">
        {trace('Components')}
        <create_list name="$racCombined"/>
        <append_list_elements name="$racCombined" other="$racParts"/>
        <append_list_elements name="$racCombined" group="$targets"/>
      </do_if>
    </do_if>
  </do_if>
</add>
<replace sel="{attack}/@preferredtarget">if $racAim then $racAim else $preferredtarget</replace>
<replace sel="//set_turret_targets[@weaponmode='weaponmode.attackenemies']/@target">if $racAim then $racCombined else $targets.list</replace>
<add sel="{missiles}" pos="after">
  <do_if value="$targets.count and @$racClasses and {owner}">
    <do_if value="$turretmodes.indexof.{{weaponmode.attackfighters}} and not $targets_fighters.count">
      <do_if value="$incomingmissiles.count">
        <set_turret_targets object="this.ship" target="$incomingmissiles.list" weaponmode="weaponmode.attackfighters" preferredtarget="$incomingmissiles.random"/>
        {trace('Intercept')}
      </do_if>
      <do_elseif value="$racAim">
        <set_turret_targets object="this.ship" target="$racParts" weaponmode="weaponmode.attackfighters" preferredtarget="$racAim"/>
        {trace('Fallback')}
      </do_elseif>
    </do_if>
    <do_if value="$turretmodes.indexof.{{weaponmode.missiledefence}} and not $incomingmissiles.count and $targets_fighters.count">
      <create_list name="$racFighters"/>
      <do_for_each name="$racFighter" in="$targets_fighters">
        <do_if value="@$racFighter.isoperational and $targets.indexof.{{$racFighter}} and {free('$racFighter')}">
          <append_to_list name="$racFighters" exact="$racFighter"/>
        </do_if>
      </do_for_each>
      <do_if value="$racFighters.count">
        <set_turret_targets object="this.ship" target="$racFighters" weaponmode="weaponmode.missiledefence" preferredtarget="$racFighters.{{1}}"/>
        {trace('Fighters')}
      </do_if>
    </do_if>
  </do_if>
</add>"""
for script in ('capital','medium'):save('fight.attack.object.'+script,turrets)

# Follow the parent order only for the same large target. Do not transfer
# its focus to an unrelated enemy allocated by the squad dispatcher.
propagate=''
for actor,target in [('$_locsub','$_loctarget'),('$subordinates.{$i}','$subtarget'),('$subordinates.{$i}','$target')]:
    propagate+=f"""<add sel="//create_order[@object='{actor}'][param[@name='primarytarget' and @value='{target}']]">
      <param name="subsystemfocus" value="if @$subsystemfocus and {owner} and @{target}.exists and ({target} == $primarytarget or @{target}.container == $primarytarget) and {free('$primarytarget')} and {free('$primarytarget',actor)} then $subsystemfocus else null"/>
    </add>"""
# AL resumes at its end_selecttarget label immediately before the stock
# empty-target guard. Recover only from a missing selection, never an invalid
# commander, a protected target, or an explicit order cancellation.
recover=f"""
<add sel="//aiscript/attention[@min='unknown']/actions/do_if[@value='not $target']" pos="before">
  <do_if value="@$racOwner.exists"><set_value name="$racApplied" exact="true"/></do_if>
  <do_if value="@$subsystemfocus and @player.entity.$JFD_Trace == 1 and this.assignedcontrolled.isplayerowned and (not $racSelection? or player.age ge $racSelection)">
    <debug_text text="'[RAC] Selection ship=%1 focus=%2 primary=%3 target=%4 candidates=%5'.[this.assignedcontrolled.idcode,$subsystemfocus,@$primarytarget.idcode,@$target.class,@$locsecondarytargets.count]"/>
    <set_value name="$racSelection" exact="player.age + 8s"/>
  </do_if>
  <do_if value="not $target and @$subsystemfocus and {owner} and this.ship.iscapitalship and @$primarytarget.isoperational and $primarytarget.isclass.ship and $primarytarget.canbeattacked and {free('$primarytarget')}">
    <set_value name="$racPref" exact="$subsystemfocus"/>
    <set_value name="$racClasses" exact="null"/>
    {mapping}
    <do_if value="$racClasses">
      {search('$racApproach','$primarytarget',True)}
      <do_for_each name="$racNext" in="$racApproach">
        <do_if value="@$racNext.isfunctional and $racNext.canbeattacked and $racNext.container == $primarytarget and {free('$racNext')}">
          <set_value name="$target" exact="$racNext"/>
          {trace('Approach')}
          <break/>
        </do_if>
      </do_for_each>
      <do_if value="not $target">
        {trace('Exhausted')}
      </do_if>
    </do_if>
  </do_if>
</add>"""
# AL's selection label can repeat, and an interrupted order bypasses finish.
# Capture the effective pilot preference before AL first overwrites it.
lifecycle=f"""
<add sel="//aiscript/attention[@min='unknown']/actions/label[@name='selecttarget']" pos="after">
  <do_if value="not $racInitialized? and this.isplayerowned">
    <set_value name="$racInitialized" exact="true"/>
    <do_if value="not @$subsystemfocus and not @this.controllable.pilot.$SubTargetPref and {owner} and @$primarytarget.isoperational and @this.assignedcontrolled.commander.order.$subsystemfocus and @this.assignedcontrolled.commander.order.$primarytarget == $primarytarget and @player.entity.$JFD_Schema == 1 and @player.entity.$JFD_Enabled == 1 and @player.entity.$JFD_DutyByShip.{{this.assignedcontrolled}} == this.assignedcontrolled.commander and {free('$primarytarget')}">
      <do_for_each name="$racSlot" in="player.entity.$JFD_Slots">
        <do_if value="$racSlot.{{1}} == this.assignedcontrolled.commander and $racSlot.{{2}} == this.assignedcontrolled and $racSlot.{{4}} == this.assignedcontrolled.order and $racSlot.{{19}} == this.assignedcontrolled.subordinategroupid and $racSlot.{{20}} == player.entity.$JFD_Session and $racSlot.{{16}} == $primarytarget">
          <set_value name="$subsystemfocus" exact="this.assignedcontrolled.commander.order.$subsystemfocus"/>
          {trace('Wing')}
          <break/>
        </do_if>
      </do_for_each>
    </do_if>
    <do_if value="@$subsystemfocus and @this.controllable.pilot.exists">
      <set_value name="$racOwner" exact="this.controllable.pilot"/>
      <set_value name="$racOriginal" exact="@$racOwner.$SubTargetPref"/>
    </do_if>
  </do_if>
  <do_if value="@$racOwner.exists and $racApplied? and @$racOwner.$SubTargetPref != $subsystemfocus">
    <set_value name="$racOriginal" exact="@$racOwner.$SubTargetPref"/>
  </do_if>
</add>
<add sel="//aiscript/attention[@min='unknown']/actions/label[@name='finish']" pos="after">
  <do_if value="@$racOwner.exists and @$subsystemfocus">
    <set_value name="$subsystemfocusprev" exact="if @this.controllable.pilot == $racOwner and @$racOwner.$SubTargetPref == $subsystemfocus then $racOriginal else @this.controllable.pilot.$SubTargetPref"/>
  </do_if>
</add>
<add sel="/aiscript/on_abort" pos="prepend">
  <do_if value="@$racOwner.exists and @$subsystemfocus and @$racOwner.$SubTargetPref == $subsystemfocus">
    <set_value name="$racOwner.$SubTargetPref" exact="$racOriginal"/>
    {trace('Restored')}
  </do_if>
</add>"""
save('order.fight.attack.object',propagate+recover+lifecycle)
save('fight.attack.object.bigtarget',f"""
<add sel="//do_if[@value='$attack_i == $attackcounter and $impactingammotable.keys.count']" pos="before">
  <do_if value="{owner} and @$subsystemfocus and @$target.isoperational and $target.container == $shoottarget and {free('$shoottarget')} and {free('$target')}">
    <do_if value="$target.isclass.module and ['stationdocks','stationstorage','stationproduction','stationdefense','stationbuild'].indexof.{{$subsystemfocus}}">
      <set_value name="$module" exact="$target"/>
      <set_value name="$surfaceelement" exact="null"/>
      {trace('Module')}
    </do_if>
    <do_elseif value="$target.issurfaceelement and $target.isfunctional and {list(focus)}.indexof.{{$subsystemfocus}}">
      <set_value name="$surfaceelement" exact="$target"/>
      {trace('Surface')}
    </do_elseif>
  </do_if>
</add>""")
