# Testy klastra JovianDSS — 2026-12-02

Node A: `192.168.0.240` (`ce336040`). Node B: `192.168.0.241` (`b2ef8446`).
Użyty plik: lokalny `jdss-api-tools.exe` z commita binarki `1bb5643`.
SHA-256: `80aec936473f6df913c669a02e300c49aad01ff9186c12667f53fb04017263de`.

Pomoc zawiera wszystkie 22 polecenia. Wynik macierzy: 128/132 wywołań zakończonych kodem 0 i zwracających tabelę, komunikat o pustej liście lub parsowalny JSON.

## Wyniki według polecenia

| Polecenie | Node A — OK / wszystkie | Node B — OK / wszystkie |
|---|---:|---:|
| `list_cluster_nodes` | 2 / 2 | 2 / 2 |
| `list_cluster_resources` | 2 / 2 | 2 / 2 |
| `get_cluster_status` | 2 / 2 | 2 / 2 |
| `list_cluster_rings` | 2 / 2 | 2 / 2 |
| `list_cluster_ping_nodes` | 2 / 2 | 2 / 2 |
| `list_cluster_remote_disk_paths` | 2 / 2 | 2 / 2 |
| `list_cluster_remote_disks` | 2 / 2 | 2 / 2 |
| `list_cluster_local_disks` | 2 / 2 | 2 / 2 |
| `list_cluster_shared_disks` | 2 / 2 | 2 / 2 |
| `get_cluster_ping_nodes_policy` | 2 / 2 | 2 / 2 |
| `get_cluster_node` | 4 / 4 | 4 / 4 |
| `list_cluster_node_interfaces` | 4 / 4 | 4 / 4 |
| `list_cluster_node_pools` | 4 / 4 | 4 / 4 |
| `get_cluster_node_pool` | 2 / 2 | 2 / 2 |
| `list_cluster_node_fc_targets` | 4 / 4 | 4 / 4 |
| `get_cluster_node_fc_target` | brak danych do testu | brak danych do testu |
| `get_cluster_node_interface` | 12 / 12 | 12 / 12 |
| `get_cluster_node_status` | 2 / 4 | 2 / 4 |
| `get_cluster_ping_node` | 4 / 4 | 4 / 4 |
| `get_cluster_remote_disk_path` | 2 / 2 | 2 / 2 |
| `get_cluster_ring` | 4 / 4 | 4 / 4 |
| `get_cluster_resource` | 2 / 2 | 2 / 2 |

## Obserwacje

- Oba węzły zgłosiły stan klastra `started` i oba urządzenia jako `online`.
- `Pool-PROD` była aktywna na Node A. Lista pul Node B była pusta.
- Ringi 0 i 1 oraz ścieżka do dysków zdalnych 0 były widoczne z obu węzłów.
- Testy interfejsów objęły `bond0`, `bond1` i `eth0` obu węzłów z obu adresów API.
- Listy targetów FC były puste. Test szczegółów targetu wymaga istniejącego WWN.

## Wykonane polecenia

Uruchomione z katalogu repozytorium. `OK` i `ERROR` są komentarzami PowerShell.

```powershell
.\jdss-api-tools.exe list_cluster_nodes --node 192.168.0.240  # OK
.\jdss-api-tools.exe list_cluster_nodes --node 192.168.0.240 --json  # OK
.\jdss-api-tools.exe list_cluster_resources --node 192.168.0.240  # OK
.\jdss-api-tools.exe list_cluster_resources --node 192.168.0.240 --json  # OK
.\jdss-api-tools.exe get_cluster_status --node 192.168.0.240  # OK
.\jdss-api-tools.exe get_cluster_status --node 192.168.0.240 --json  # OK
.\jdss-api-tools.exe list_cluster_rings --node 192.168.0.240  # OK
.\jdss-api-tools.exe list_cluster_rings --node 192.168.0.240 --json  # OK
.\jdss-api-tools.exe list_cluster_ping_nodes --node 192.168.0.240  # OK
.\jdss-api-tools.exe list_cluster_ping_nodes --node 192.168.0.240 --json  # OK
.\jdss-api-tools.exe list_cluster_remote_disk_paths --node 192.168.0.240  # OK
.\jdss-api-tools.exe list_cluster_remote_disk_paths --node 192.168.0.240 --json  # OK
.\jdss-api-tools.exe list_cluster_remote_disks --node 192.168.0.240  # OK
.\jdss-api-tools.exe list_cluster_remote_disks --node 192.168.0.240 --json  # OK
.\jdss-api-tools.exe list_cluster_local_disks --node 192.168.0.240  # OK
.\jdss-api-tools.exe list_cluster_local_disks --node 192.168.0.240 --json  # OK
.\jdss-api-tools.exe list_cluster_shared_disks --node 192.168.0.240  # OK
.\jdss-api-tools.exe list_cluster_shared_disks --node 192.168.0.240 --json  # OK
.\jdss-api-tools.exe get_cluster_ping_nodes_policy --node 192.168.0.240  # OK
.\jdss-api-tools.exe get_cluster_ping_nodes_policy --node 192.168.0.240 --json  # OK
.\jdss-api-tools.exe get_cluster_node --node 192.168.0.240 --node_id ce336040  # OK
.\jdss-api-tools.exe get_cluster_node --node 192.168.0.240 --node_id ce336040 --json  # OK
.\jdss-api-tools.exe get_cluster_node --node 192.168.0.240 --node_id b2ef8446  # OK
.\jdss-api-tools.exe get_cluster_node --node 192.168.0.240 --node_id b2ef8446 --json  # OK
.\jdss-api-tools.exe list_cluster_node_interfaces --node 192.168.0.240 --node_id ce336040  # OK
.\jdss-api-tools.exe list_cluster_node_interfaces --node 192.168.0.240 --node_id ce336040 --json  # OK
.\jdss-api-tools.exe list_cluster_node_interfaces --node 192.168.0.240 --node_id b2ef8446  # OK
.\jdss-api-tools.exe list_cluster_node_interfaces --node 192.168.0.240 --node_id b2ef8446 --json  # OK
.\jdss-api-tools.exe list_cluster_node_pools --node 192.168.0.240 --node_id ce336040  # OK
.\jdss-api-tools.exe list_cluster_node_pools --node 192.168.0.240 --node_id ce336040 --json  # OK
.\jdss-api-tools.exe list_cluster_node_pools --node 192.168.0.240 --node_id b2ef8446  # OK
.\jdss-api-tools.exe list_cluster_node_pools --node 192.168.0.240 --node_id b2ef8446 --json  # OK
.\jdss-api-tools.exe get_cluster_node_pool --node 192.168.0.240 --node_id ce336040 --pool Pool-PROD  # OK
.\jdss-api-tools.exe get_cluster_node_pool --node 192.168.0.240 --node_id ce336040 --pool Pool-PROD --json  # OK
.\jdss-api-tools.exe list_cluster_node_fc_targets --node 192.168.0.240 --node_id ce336040  # OK
.\jdss-api-tools.exe list_cluster_node_fc_targets --node 192.168.0.240 --node_id ce336040 --json  # OK
.\jdss-api-tools.exe list_cluster_node_fc_targets --node 192.168.0.240 --node_id b2ef8446  # OK
.\jdss-api-tools.exe list_cluster_node_fc_targets --node 192.168.0.240 --node_id b2ef8446 --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id ce336040 --interface bond0  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id ce336040 --interface bond0 --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id ce336040 --interface bond1  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id ce336040 --interface bond1 --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id b2ef8446 --interface bond0  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id b2ef8446 --interface bond0 --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id b2ef8446 --interface bond1  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id b2ef8446 --interface bond1 --json  # OK
.\jdss-api-tools.exe get_cluster_node_status --node 192.168.0.240 --node_id ce336040  # OK
.\jdss-api-tools.exe get_cluster_node_status --node 192.168.0.240 --node_id ce336040 --json  # OK
.\jdss-api-tools.exe get_cluster_node_status --node 192.168.0.240 --node_id b2ef8446  # ERROR
.\jdss-api-tools.exe get_cluster_node_status --node 192.168.0.240 --node_id b2ef8446 --json  # ERROR
.\jdss-api-tools.exe get_cluster_ping_node --node 192.168.0.240 --address 192.168.0.254  # OK
.\jdss-api-tools.exe get_cluster_ping_node --node 192.168.0.240 --address 192.168.0.254 --json  # OK
.\jdss-api-tools.exe get_cluster_ping_node --node 192.168.0.240 --address 192.168.0.29  # OK
.\jdss-api-tools.exe get_cluster_ping_node --node 192.168.0.240 --address 192.168.0.29 --json  # OK
.\jdss-api-tools.exe get_cluster_remote_disk_path --node 192.168.0.240 --path_id 0  # OK
.\jdss-api-tools.exe get_cluster_remote_disk_path --node 192.168.0.240 --path_id 0 --json  # OK
.\jdss-api-tools.exe get_cluster_ring --node 192.168.0.240 --ring_id 0  # OK
.\jdss-api-tools.exe get_cluster_ring --node 192.168.0.240 --ring_id 0 --json  # OK
.\jdss-api-tools.exe get_cluster_ring --node 192.168.0.240 --ring_id 1  # OK
.\jdss-api-tools.exe get_cluster_ring --node 192.168.0.240 --ring_id 1 --json  # OK
.\jdss-api-tools.exe get_cluster_resource --node 192.168.0.240 --pool Pool-PROD  # OK
.\jdss-api-tools.exe get_cluster_resource --node 192.168.0.240 --pool Pool-PROD --json  # OK
.\jdss-api-tools.exe list_cluster_nodes --node 192.168.0.241  # OK
.\jdss-api-tools.exe list_cluster_nodes --node 192.168.0.241 --json  # OK
.\jdss-api-tools.exe list_cluster_resources --node 192.168.0.241  # OK
.\jdss-api-tools.exe list_cluster_resources --node 192.168.0.241 --json  # OK
.\jdss-api-tools.exe get_cluster_status --node 192.168.0.241  # OK
.\jdss-api-tools.exe get_cluster_status --node 192.168.0.241 --json  # OK
.\jdss-api-tools.exe list_cluster_rings --node 192.168.0.241  # OK
.\jdss-api-tools.exe list_cluster_rings --node 192.168.0.241 --json  # OK
.\jdss-api-tools.exe list_cluster_ping_nodes --node 192.168.0.241  # OK
.\jdss-api-tools.exe list_cluster_ping_nodes --node 192.168.0.241 --json  # OK
.\jdss-api-tools.exe list_cluster_remote_disk_paths --node 192.168.0.241  # OK
.\jdss-api-tools.exe list_cluster_remote_disk_paths --node 192.168.0.241 --json  # OK
.\jdss-api-tools.exe list_cluster_remote_disks --node 192.168.0.241  # OK
.\jdss-api-tools.exe list_cluster_remote_disks --node 192.168.0.241 --json  # OK
.\jdss-api-tools.exe list_cluster_local_disks --node 192.168.0.241  # OK
.\jdss-api-tools.exe list_cluster_local_disks --node 192.168.0.241 --json  # OK
.\jdss-api-tools.exe list_cluster_shared_disks --node 192.168.0.241  # OK
.\jdss-api-tools.exe list_cluster_shared_disks --node 192.168.0.241 --json  # OK
.\jdss-api-tools.exe get_cluster_ping_nodes_policy --node 192.168.0.241  # OK
.\jdss-api-tools.exe get_cluster_ping_nodes_policy --node 192.168.0.241 --json  # OK
.\jdss-api-tools.exe get_cluster_node --node 192.168.0.241 --node_id ce336040  # OK
.\jdss-api-tools.exe get_cluster_node --node 192.168.0.241 --node_id ce336040 --json  # OK
.\jdss-api-tools.exe get_cluster_node --node 192.168.0.241 --node_id b2ef8446  # OK
.\jdss-api-tools.exe get_cluster_node --node 192.168.0.241 --node_id b2ef8446 --json  # OK
.\jdss-api-tools.exe list_cluster_node_interfaces --node 192.168.0.241 --node_id ce336040  # OK
.\jdss-api-tools.exe list_cluster_node_interfaces --node 192.168.0.241 --node_id ce336040 --json  # OK
.\jdss-api-tools.exe list_cluster_node_interfaces --node 192.168.0.241 --node_id b2ef8446  # OK
.\jdss-api-tools.exe list_cluster_node_interfaces --node 192.168.0.241 --node_id b2ef8446 --json  # OK
.\jdss-api-tools.exe list_cluster_node_pools --node 192.168.0.241 --node_id ce336040  # OK
.\jdss-api-tools.exe list_cluster_node_pools --node 192.168.0.241 --node_id ce336040 --json  # OK
.\jdss-api-tools.exe list_cluster_node_pools --node 192.168.0.241 --node_id b2ef8446  # OK
.\jdss-api-tools.exe list_cluster_node_pools --node 192.168.0.241 --node_id b2ef8446 --json  # OK
.\jdss-api-tools.exe get_cluster_node_pool --node 192.168.0.241 --node_id ce336040 --pool Pool-PROD  # OK
.\jdss-api-tools.exe get_cluster_node_pool --node 192.168.0.241 --node_id ce336040 --pool Pool-PROD --json  # OK
.\jdss-api-tools.exe list_cluster_node_fc_targets --node 192.168.0.241 --node_id ce336040  # OK
.\jdss-api-tools.exe list_cluster_node_fc_targets --node 192.168.0.241 --node_id ce336040 --json  # OK
.\jdss-api-tools.exe list_cluster_node_fc_targets --node 192.168.0.241 --node_id b2ef8446  # OK
.\jdss-api-tools.exe list_cluster_node_fc_targets --node 192.168.0.241 --node_id b2ef8446 --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id ce336040 --interface bond0  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id ce336040 --interface bond0 --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id ce336040 --interface bond1  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id ce336040 --interface bond1 --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id b2ef8446 --interface bond0  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id b2ef8446 --interface bond0 --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id b2ef8446 --interface bond1  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id b2ef8446 --interface bond1 --json  # OK
.\jdss-api-tools.exe get_cluster_node_status --node 192.168.0.241 --node_id ce336040  # ERROR
.\jdss-api-tools.exe get_cluster_node_status --node 192.168.0.241 --node_id ce336040 --json  # ERROR
.\jdss-api-tools.exe get_cluster_node_status --node 192.168.0.241 --node_id b2ef8446  # OK
.\jdss-api-tools.exe get_cluster_node_status --node 192.168.0.241 --node_id b2ef8446 --json  # OK
.\jdss-api-tools.exe get_cluster_ping_node --node 192.168.0.241 --address 192.168.0.254  # OK
.\jdss-api-tools.exe get_cluster_ping_node --node 192.168.0.241 --address 192.168.0.254 --json  # OK
.\jdss-api-tools.exe get_cluster_ping_node --node 192.168.0.241 --address 192.168.0.29  # OK
.\jdss-api-tools.exe get_cluster_ping_node --node 192.168.0.241 --address 192.168.0.29 --json  # OK
.\jdss-api-tools.exe get_cluster_remote_disk_path --node 192.168.0.241 --path_id 0  # OK
.\jdss-api-tools.exe get_cluster_remote_disk_path --node 192.168.0.241 --path_id 0 --json  # OK
.\jdss-api-tools.exe get_cluster_ring --node 192.168.0.241 --ring_id 0  # OK
.\jdss-api-tools.exe get_cluster_ring --node 192.168.0.241 --ring_id 0 --json  # OK
.\jdss-api-tools.exe get_cluster_ring --node 192.168.0.241 --ring_id 1  # OK
.\jdss-api-tools.exe get_cluster_ring --node 192.168.0.241 --ring_id 1 --json  # OK
.\jdss-api-tools.exe get_cluster_resource --node 192.168.0.241 --pool Pool-PROD  # OK
.\jdss-api-tools.exe get_cluster_resource --node 192.168.0.241 --pool Pool-PROD --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id ce336040 --interface eth0  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id ce336040 --interface eth0 --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id b2ef8446 --interface eth0  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.240 --node_id b2ef8446 --interface eth0 --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id ce336040 --interface eth0  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id ce336040 --interface eth0 --json  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id b2ef8446 --interface eth0  # OK
.\jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.241 --node_id b2ef8446 --interface eth0 --json  # OK
```

## Błędy

- `get_cluster_node_status --node 192.168.0.240 --node_id b2ef8446` — 2026-12-02 15:00:54  Error: Unexpected cluster status from cluster node b2ef8446 on 192.168.0.240
- `get_cluster_node_status --node 192.168.0.240 --node_id b2ef8446 --json` — 2026-12-02 15:00:54  Error: Unexpected cluster status from cluster node b2ef8446 on 192.168.0.240
- `get_cluster_node_status --node 192.168.0.241 --node_id ce336040` — 2026-12-02 15:01:52  Error: Unexpected cluster status from cluster node ce336040 on 192.168.0.241
- `get_cluster_node_status --node 192.168.0.241 --node_id ce336040 --json` — 2026-12-02 15:01:53  Error: Unexpected cluster status from cluster node ce336040 on 192.168.0.241

## Poprawka i retest

`get_cluster_node_status` odrzucał odpowiedź API dla drugiego węzła, gdy zawierała `status` bez pola `enabled`. Po poprawce tabela pokazuje `Unavailable` dla tego pola, a JSON zwraca `"enabled": null`. W przypadku lokalnego węzła i statusu całego klastra odczyt pola pozostał poprawny.

Retest ze źródeł: 12/12 OK.

```powershell
python .\jdss-api-tools.py get_cluster_status --node 192.168.0.240  # OK
python .\jdss-api-tools.py get_cluster_status --node 192.168.0.240 --json  # OK
python .\jdss-api-tools.py get_cluster_node_status --node 192.168.0.240 --node_id ce336040  # OK
python .\jdss-api-tools.py get_cluster_node_status --node 192.168.0.240 --node_id ce336040 --json  # OK
python .\jdss-api-tools.py get_cluster_node_status --node 192.168.0.240 --node_id b2ef8446  # OK
python .\jdss-api-tools.py get_cluster_node_status --node 192.168.0.240 --node_id b2ef8446 --json  # OK
python .\jdss-api-tools.py get_cluster_status --node 192.168.0.241  # OK
python .\jdss-api-tools.py get_cluster_status --node 192.168.0.241 --json  # OK
python .\jdss-api-tools.py get_cluster_node_status --node 192.168.0.241 --node_id ce336040  # OK
python .\jdss-api-tools.py get_cluster_node_status --node 192.168.0.241 --node_id ce336040 --json  # OK
python .\jdss-api-tools.py get_cluster_node_status --node 192.168.0.241 --node_id b2ef8446  # OK
python .\jdss-api-tools.py get_cluster_node_status --node 192.168.0.241 --node_id b2ef8446 --json  # OK
```

## Ponowne testy EXE z `94236a2`

Powtórzono wszystkie 132 wywołania z sekcji „Wykonane polecenia”. Wynik **132/132**. Pomoc `--help` zawierała wszystkie 22 polecenia klastrowe.

SHA-256 użytego EXE: `1f9352029c58702b51d86e9cdd11bc9b515e7e6e16c254685b58df1b794fecf5`.

| Polecenie | Node A tabela | Node A JSON | Node B tabela | Node B JSON |
|---|---:|---:|---:|---:|
| `list_cluster_nodes` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_resources` | 1/1 | 1/1 | 1/1 | 1/1 |
| `get_cluster_status` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_rings` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_ping_nodes` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_remote_disk_paths` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_remote_disks` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_local_disks` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_shared_disks` | 1/1 | 1/1 | 1/1 | 1/1 |
| `get_cluster_ping_nodes_policy` | 1/1 | 1/1 | 1/1 | 1/1 |
| `get_cluster_node` | 2/2 | 2/2 | 2/2 | 2/2 |
| `list_cluster_node_interfaces` | 2/2 | 2/2 | 2/2 | 2/2 |
| `list_cluster_node_pools` | 2/2 | 2/2 | 2/2 | 2/2 |
| `get_cluster_node_pool` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_node_fc_targets` | 2/2 | 2/2 | 2/2 | 2/2 |
| `get_cluster_node_interface` | 6/6 | 6/6 | 6/6 | 6/6 |
| `get_cluster_node_status` | 2/2 | 2/2 | 2/2 | 2/2 |
| `get_cluster_ping_node` | 2/2 | 2/2 | 2/2 | 2/2 |
| `get_cluster_remote_disk_path` | 1/1 | 1/1 | 1/1 | 1/1 |
| `get_cluster_ring` | 2/2 | 2/2 | 2/2 | 2/2 |
| `get_cluster_resource` | 1/1 | 1/1 | 1/1 | 1/1 |
| `get_cluster_node_fc_target` | brak WWN | brak WWN | brak WWN | brak WWN |

`get_cluster_node_status`: 8/8. Sprawdzono `started` oraz `yes` w tabeli i `true` w JSON dla lokalnego węzła. Dla drugiego węzła oczekiwano `Unavailable` i `null`.

Szczegóły puli testowano z obu adresów dla `Pool-PROD` na Node A. Poprzedni przebieg nie wykazał puli na Node B. Sprawdzenie szczegółów targetu FC wymaga istniejącego WWN.

### Ponowna kontrola targetów FC

Polecenie `list_cluster_node_fc_targets --json` uruchomiono dla obu identyfikatorów węzłów przez oba adresy API, Node A (`192.168.0.240`) i Node B (`192.168.0.241`). Wszystkie cztery zapytania zakończyły się poprawnie i zwróciły puste listy (`[]`). Nadal brakuje WWN do testu `get_cluster_node_fc_target`.

### Test nieistniejącego WWN

W lokalnym EXE z commita `94236a2` sprawdzono `get_cluster_node_fc_target --wwn 21:00:00:00:00:00:00:01` z lokalnym `--node_id` każdego węzła.

| Węzeł API | ID węzła | Format | Kod wyjścia | stdout | stderr |
|---|---|---|---:|---|---|
| Node A (`192.168.0.240`) | `ce336040` | tabela | 1 | komunikat błędu bez tabeli | pusty |
| Node A (`192.168.0.240`) | `ce336040` | `--json` | 1 | pusty | komunikat błędu |
| Node B (`192.168.0.241`) | `b2ef8446` | tabela | 1 | komunikat błędu bez tabeli | pusty |
| Node B (`192.168.0.241`) | `b2ef8446` | `--json` | 1 | pusty | komunikat błędu |

Wszystkie cztery wywołania zgłosiły `Target 21:00:00:00:00:00:00:01 not exists.`

### Test nieprawidłowego formatu WWN

W lokalnym EXE z commita `94236a2` użyto `get_cluster_node_fc_target --wwn 21:00:ZZ:00:00:00:00:01` z lokalnym `--node_id` każdego węzła.

| Węzeł API | ID węzła | Format | Kod wyjścia | stdout | stderr |
|---|---|---|---:|---|---|
| Node A (`192.168.0.240`) | `ce336040` | tabela | 2 | pusty | komunikat błędu |
| Node A (`192.168.0.240`) | `ce336040` | `--json` | 2 | pusty | komunikat błędu |
| Node B (`192.168.0.241`) | `b2ef8446` | tabela | 2 | pusty | komunikat błędu |
| Node B (`192.168.0.241`) | `b2ef8446` | `--json` | 2 | pusty | komunikat błędu |

Komunikaty z `stderr`:

- `jdss-api-tools: error: get_cluster_node_fc_target requires a valid --wwn (eight colon-separated hex bytes)`

### Test braku parametru `--wwn`

W lokalnym EXE z commita `94236a2` uruchomiono `get_cluster_node_fc_target --node <IP> --node_id <ID>` dla lokalnego identyfikatora każdego węzła, w trybie tabeli i z `--json`.

| Węzeł API | ID węzła | Format | Kod wyjścia | stdout | stderr |
|---|---|---|---:|---|---|
| Node A (`192.168.0.240`) | `ce336040` | tabela | 2 | pusty | komunikat błędu |
| Node A (`192.168.0.240`) | `ce336040` | `--json` | 2 | pusty | komunikat błędu |
| Node B (`192.168.0.241`) | `b2ef8446` | tabela | 2 | pusty | komunikat błędu |
| Node B (`192.168.0.241`) | `b2ef8446` | `--json` | 2 | pusty | komunikat błędu |

Komunikat z `stderr`:

- `jdss-api-tools: error: get_cluster_node_fc_target requires a valid --wwn (eight colon-separated hex bytes)`

### Test braku parametru `--node_id`

W lokalnym EXE z commita `94236a2` uruchomiono `get_cluster_node_fc_target --node <IP> --wwn 21:00:00:00:00:00:00:01` bez `--node_id`.

| Węzeł API | Format | Kod wyjścia | stdout | stderr |
|---|---|---:|---|---|
| Node A (`192.168.0.240`) | tabela | 2 | pusty | komunikat błędu |
| Node A (`192.168.0.240`) | `--json` | 2 | pusty | komunikat błędu |
| Node B (`192.168.0.241`) | tabela | 2 | pusty | komunikat błędu |
| Node B (`192.168.0.241`) | `--json` | 2 | pusty | komunikat błędu |

Komunikat z `stderr`

- `jdss-api-tools: error: get_cluster_node_fc_target requires a valid --node_id`

### Test nieistniejącego identyfikatora węzła

Uruchomiono `get_cluster_node_fc_target --node <IP> --node_id deadbeef --wwn 21:00:00:00:00:00:00:01` na obu adresach API. ID węzła i WWN miały poprawny format.

| Węzeł API | Format | Kod wyjścia | stdout | stderr |
|---|---|---:|---|---|
| Node A (`192.168.0.240`) | tabela | 1 | komunikat błędu bez tabeli | pusty |
| Node A (`192.168.0.240`) | `--json` | 1 | pusty | komunikat błędu |
| Node B (`192.168.0.241`) | tabela | 1 | komunikat błędu bez tabeli | pusty |
| Node B (`192.168.0.241`) | `--json` | 1 | pusty | komunikat błędu |

Wszystkie cztery wywołania zgłosiły `Unknown node deadbeef`.

### Test nieprawidłowego formatu identyfikatora węzła

W lokalnym EXE z commita `94236a2` uruchomiono `get_cluster_node_fc_target --node <IP> --node_id zz336040 --wwn 21:00:00:00:00:00:00:01`. ID zawierało znaki spoza zakresu szesnastkowego, a WWN miał poprawny format.

| Węzeł API | Format | Kod wyjścia | stdout | stderr |
|---|---|---:|---|---|
| Node A (`192.168.0.240`) | tabela | 1 | tekst | pusty |
| Node A (`192.168.0.240`) | `--json` | 1 | pusty | komunikat błędu |
| Node B (`192.168.0.241`) | tabela | 1 | tekst | pusty |
| Node B (`192.168.0.241`) | `--json` | 1 | pusty | komunikat błędu |

Zaobserwowany komunikat błędu

- `2026-12-02 15:22:29  Error: Could not read /cluster/nodes/zz336040/fc-targets/21%3A00%3A00%3A00%3A00%3A00%3A00%3A01 from 192.168.0.240: Unknown node zz336040`
- `2026-12-02 15:22:31  Error: Could not read /cluster/nodes/zz336040/fc-targets/21%3A00%3A00%3A00%3A00%3A00%3A00%3A01 from 192.168.0.240: Unknown node zz336040`
- `2026-12-02 15:22:33  Error: Could not read /cluster/nodes/zz336040/fc-targets/21%3A00%3A00%3A00%3A00%3A00%3A00%3A01 from 192.168.0.241: Unknown node zz336040`
- `2026-12-02 15:22:34  Error: Could not read /cluster/nodes/zz336040/fc-targets/21%3A00%3A00%3A00%3A00%3A00%3A00%3A01 from 192.168.0.241: Unknown node zz336040`

### Retest walidacji formatu identyfikatora węzła

Po poprawce uruchomiono polecenie ze źródła z `--node_id zz336040` i `--wwn 21:00:00:00:00:00:00:01`. W czterech próbach próba połączenia lub wysłania żądania HTTP zakończyłaby test kodem 99.

| Węzeł API | Tryb | Kod wyjścia | stdout | stderr |
|---|---|---:|---|---|
| Node A (`192.168.0.240`) | tabela | 2 | pusty | błąd walidacji |
| Node A (`192.168.0.240`) | `--json` | 2 | pusty | błąd walidacji |
| Node B (`192.168.0.241`) | tabela | 2 | pusty | błąd walidacji |
| Node B (`192.168.0.241`) | `--json` | 2 | pusty | błąd walidacji |

Każda próba zakończyła się przed wysłaniem żądania. Komunikat brzmiał `get_cluster_node_fc_target requires a valid --node_id (eight hexadecimal digits)`. W czterech próbach kontrolnych z rzeczywistymi identyfikatorami węzłów API zwróciło błąd braku targetu i CLI zakończyło się kodem 1.

## Ponowne testy EXE z `dab8129`

Powtórzono macierz z sekcji „Wykonane polecenia”. Wynik **132/132**. Pomoc `--help` zawierała 22 polecenia klastrowe.

| Polecenie | Node A tabela | Node A JSON | Node B tabela | Node B JSON |
|---|---:|---:|---:|---:|
| `list_cluster_nodes` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_resources` | 1/1 | 1/1 | 1/1 | 1/1 |
| `get_cluster_status` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_rings` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_ping_nodes` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_remote_disk_paths` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_remote_disks` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_local_disks` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_shared_disks` | 1/1 | 1/1 | 1/1 | 1/1 |
| `get_cluster_ping_nodes_policy` | 1/1 | 1/1 | 1/1 | 1/1 |
| `get_cluster_node` | 2/2 | 2/2 | 2/2 | 2/2 |
| `list_cluster_node_interfaces` | 2/2 | 2/2 | 2/2 | 2/2 |
| `list_cluster_node_pools` | 2/2 | 2/2 | 2/2 | 2/2 |
| `get_cluster_node_pool` | 1/1 | 1/1 | 1/1 | 1/1 |
| `list_cluster_node_fc_targets` | 2/2 | 2/2 | 2/2 | 2/2 |
| `get_cluster_node_interface` | 6/6 | 6/6 | 6/6 | 6/6 |
| `get_cluster_node_status` | 2/2 | 2/2 | 2/2 | 2/2 |
| `get_cluster_ping_node` | 2/2 | 2/2 | 2/2 | 2/2 |
| `get_cluster_remote_disk_path` | 1/1 | 1/1 | 1/1 | 1/1 |
| `get_cluster_ring` | 2/2 | 2/2 | 2/2 | 2/2 |
| `get_cluster_resource` | 1/1 | 1/1 | 1/1 | 1/1 |
| `get_cluster_node_fc_target` | brak WWN | brak WWN | brak WWN | brak WWN |

Test walidacji `get_cluster_node_fc_target --node_id zz336040 --wwn 21:00:00:00:00:00:00:01`: **4/4**. Oczekiwano kodu 2, pustego stdout i komunikatu o ośmiu znakach szesnastkowych na stderr, w tabeli i JSON dla obu adresów.

Listy targetów FC zweryfikowano w macierzy. Próba odczytu szczegółów istniejącego targetu wymaga WWN.

### Ponowna kontrola targetów FC po testach EXE z `dab8129`

Sprawdzono listy targetów FC dla obu identyfikatorów węzłów przez oba adresy API, Node A (`192.168.0.240`) i Node B (`192.168.0.241`). Wszystkie cztery wywołania `list_cluster_node_fc_targets --json` zwróciły puste listy (`[]`). Nadal brakuje WWN do testu `get_cluster_node_fc_target`.

## Testy odczytu iSCSI

Każde polecenie uruchomiono z lokalnego `jdss-api-tools.exe`, podając `--node 192.168.0.240` dla Node A i `--node 192.168.0.241` dla Node B. Dla każdej pary polecenie–węzeł sprawdzono tryb tabeli i `--json`. Wszystkie 12 wywołań zakończyło się kodem 0.

| Polecenie | Node A — tabela | Node A — JSON | Node B — tabela | Node B — JSON |
|---|---|---|---|---|
| `list_iscsi_targets` | targety w `Pool-PROD` | 2 targety | komunikat o braku targetów | `[]` |
| `list_iscsi_luns` | LUN-y w `Pool-PROD` | 4 LUN-y | komunikat o braku LUN-ów | `[]` |
| `list_iscsi_portals` | powiązania portali w `Pool-PROD` | 2 wpisy powiązań | komunikat o braku powiązań | `[]` |
