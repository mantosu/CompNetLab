[switchB]display stp
CIST Global Information:
  Mode                :RSTP
  CIST Bridge         :32768.d868-5266-b221
  Config Times        :Hello 2s MaxAge 20s FwDly 15s MaxHop 20
  Active Times        :Hello 2s MaxAge 20s FwDly 15s MaxHop 20
  CIST Root/ERPC      :0.e000-8446-eff0 / 40000
  CIST RegRoot/IRPC   :32768.d868-5266-b221 / 0 (This bridge is the root)
  CIST RootPortId     :128.24 (GE1/0/24)
  BPDU-Protection     :Disabled
  TC or TCN received  :363
  TC count per hello  :0
  STP Converge Mode   :Normal
  Share region-configuration :Enabled
  Time since last TC  :0 days 0h:2m:9s
  Number of TC        :110
  Last TC occurred    :GE1/0/24
  Topo Change Flag    :0

[switchB]display stp brief
 MSTID  Port                        Role  STP State     Protection      Cost    Edged
     0  GE1/0/1                     DESI  forwarding    none           20000    disable
     0  GE1/0/2                     DESI  forwarding    none           20000    disable
     0  GE1/0/3                     DESI  forwarding    none           20000    enable
     0  GE1/0/24                    ROOT  forwarding    none           20000    disable



