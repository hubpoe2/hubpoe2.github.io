#!/bin/sh
# Usage : prix.sh DOSSIER_DATA  (télécharge les prix poe.ninja)
B=https://poe.ninja/poe2/api/economy; L=league=Conquerors+of+Wraeclast; mkdir -p "$1"
{ for t in UniqueWeapons UniqueArmours UniqueAccessories UniqueFlasks UniqueCharms UniqueJewels UniqueSanctumRelics UniqueTablets; do echo "$B/stash/current/item/overview?$L&type=$t $1/s_$t.json"; done
for t in Fragments Currency Abyss LineageSupportGems Idols Runes Ritual Expedition Verisium Forgemarks SoulCores Breach Delirium Essences; do echo "$B/exchange/current/overview?$L&type=$t $1/x_$t.json"; done; } | xargs -P 6 -n 2 sh -c 'curl -sf -m 30 -o "$1.tmp" "$0" && mv "$1.tmp" "$1" || echo "ECHEC $1"'
