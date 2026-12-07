[switchB]display stp inter g1/0/1
CIST Global Information:
  Mode                :RSTP
  CIST Bridge         :32768.d868-5266-b221
  Config Times        :Hello 2s MaxAge 20s FwDly 15s MaxHop 20
  Active Times        :Hello 2s MaxAge 20s FwDly 15s MaxHop 20
  CIST Root/ERPC      :4096.e000-8467-5bb0 / 20000
  CIST RegRoot/IRPC   :32768.d868-5266-b221 / 0 (This bridge is the root)
  CIST RootPortId     :128.1 (GE1/0/1)
  BPDU-Protection     :Disabled
  TC or TCN received  :439
  TC count per hello  :0
  STP Converge Mode   :Normal
  Share region-configuration :Enabled
  Time since last TC  :0 days 0h:1m:41s
  Number of TC        :129
  Last TC occurred    :GE1/0/1
  Topo Change Flag    :0

CIST Port Information:
  Port Id             :1
  Port Name           :GE1/0/1
  Port State          :Forwarding
  Port Protocol       :Enabled
  Port Role           :Root Port
  Port Priority       :128
  Port Cost(Dot1T)    :Config=auto / Active=20000
  Designated Bridge/Port   :4096.e000-8467-5bb0 / 128.33
  Port Edged          :Config=default / Active=disabled
  Point-to-point      :Config=auto / Active=true
  Transit Limit       :6 packets/s
  Protection Type     :None
  Port STP Mode       :RSTP
  Port Protocol Type  :Config=auto / Active=dot1s
  BPDU Encapsulation  :Config=stp / Active=stp
  PortTimes           :Hello 2s MaxAge 20s FwDly 15s RemHop 0
  TC or TCN send      :332
  TC or TCN received  :14
  TC Restriction      :False
  BPDU Sent           :0
           TCN: 0, Config: 0, RST: 1843, MST: 0
  BPDU Received       :68
           TCN: 0, Config: 0, RST: 68, MST: 0
  Last forwarding time:2024-11-24 17:16:09
  Message Age         :0


[switchB]display stp inter g1/0/2
CIST Global Information:
  Mode                :RSTP
  CIST Bridge         :32768.d868-5266-b221
  Config Times        :Hello 2s MaxAge 20s FwDly 15s MaxHop 20
  Active Times        :Hello 2s MaxAge 20s FwDly 15s MaxHop 20
  CIST Root/ERPC      :4096.e000-8467-5bb0 / 20000
  CIST RegRoot/IRPC   :32768.d868-5266-b221 / 0 (This bridge is the root)
  CIST RootPortId     :128.1 (GE1/0/1)
  BPDU-Protection     :Disabled
  TC or TCN received  :439
  TC count per hello  :0
  STP Converge Mode   :Normal
  Share region-configuration :Enabled
  Time since last TC  :0 days 0h:2m:50s
  Number of TC        :129
  Last TC occurred    :GE1/0/1
  Topo Change Flag    :0

CIST Port Information:
  Port Id             :2
  Port Name           :GE1/0/2
  Port State          :Discarding
  Port Protocol       :Enabled
  Port Role           :Alternate Port
  Port Priority       :128
  Port Cost(Dot1T)    :Config=auto / Active=20000
  Designated Bridge/Port   :4096.e000-8467-5bb0 / 128.34
  Port Edged          :Config=default / Active=disabled
  Point-to-point      :Config=auto / Active=true
  Transit Limit       :6 packets/s
  Protection Type     :None
  Port STP Mode       :RSTP
  Port Protocol Type  :Config=auto / Active=dot1s
  BPDU Encapsulation  :Config=stp / Active=stp
  PortTimes           :Hello 2s MaxAge 20s FwDly 15s RemHop 0
  TC or TCN send      :301
  TC or TCN received  :9
  TC Restriction      :False
  BPDU Sent           :0
           TCN: 0, Config: 0, RST: 1523, MST: 0
  BPDU Received       :98
           TCN: 0, Config: 0, RST: 98, MST: 0
  Last forwarding time:2024-11-24 17:05:40
  Message Age         :0
