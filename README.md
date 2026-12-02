 ![Project Icon](JovianDSS-Logo.png)
# jdss-api-tools


<b>Execute single or batch commands for automated setup or to control JovianDSS remotely.</b>


REST API readiness is checked directly over HTTPS. An ICMP echo reply is not required.
REST API operations prefer v4. For compatible operations, the tool selects v3 if the node
does not support the v4 connection endpoint. Read-only requests may also fall back when
the v4 endpoint is unavailable. Use --api_version v3 or --api_version v4 to select a version
explicitly. Operations that require v4 never fall back.

To verify the node's TLS certificate with your own CA bundle, pass --ca_cert FILE.pem.
The certificate must match the node IP address. Example:
    jdss-api-tools list_disks --node 192.168.0.220 --ca_cert C:/certs/jovian-ca.pem


Use --json for get_destination_flag, list_odp_tasks, get_odp_task, list_disks, list_volumes, list_pools, list_shares, disk_health,
list_iscsi_targets, list_iscsi_luns, list_fc_targets, list_fc_luns, list_fc_groups, list_fc_initiators, list_iscsi_initiators, list_iscsi_portals, list_vips, list_network_interfaces, list_network_routes, list_dns_servers, get_default_gateway, list_ntp_servers, get_timezone, get_system_time, get_ntp_status, get_hostname, get_server_name, get_server_description, get_product_version, get_serial_number, get_license_status, list_support_plans, list_license_extensions, get_license_agreement, list_cluster_nodes, list_cluster_resources, get_cluster_status, list_cluster_rings, list_cluster_ping_nodes, list_cluster_remote_disk_paths, list_cluster_remote_disks, list_cluster_local_disks, list_cluster_shared_disks, get_cluster_ping_nodes_policy, get_cluster_node, list_cluster_node_interfaces, list_cluster_node_pools, get_cluster_node_pool, list_cluster_node_fc_targets, get_cluster_node_fc_target, get_cluster_node_interface, get_cluster_node_status, get_cluster_ping_node, get_cluster_remote_disk_path, get_cluster_ring, get_cluster_resource, get_pool, list_pool_disks, get_pool_disk, list_pool_vdevs, get_pool_vdev, list_pool_vdev_disks, get_pool_vdev_disk, get_pool_scrub_status, get_pool_scrub_schedule, get_pool_trim_status, get_pool_initialize_status, get_pool_resilver_status, get_pool_iostats, get_pool_encryption_status, get_pool_dedup_status, get_pool_autoreplace_status, get_pool_import_status, get_pool_special_small_blocks, get_pool_sysvol_upgrade_status, get_pool_license_storage_capacity, get_pool_operation, get_pool_status, get_pool_health, get_pool_size, get_pool_available, get_pool_used, get_pool_usage_percent, get_pool_available_percent, get_pool_capacity, get_pool_fragmentation, get_pool_expand_size, get_pool_autoexpand_status, get_pool_failmode, get_pool_readonly_status, get_pool_multihost_status, list_iscsi_sessions, rollback_snapshot --preview, info and list_snapshots. On success, stdout contains one JSON
document. Lists return arrays, and task details, disk details, flag state, default gateway, time zone, system time, NTP status, host name, server name, server description, product version, serial number, license status, license agreement status, cluster status, ping node policy, cluster node details, cluster node pool details, FC target details, cluster interface details, ping node details, remote disk path details, ring details, cluster resource details, pool details, pool disk details, vdev details, vdev disk details, scrub status, TRIM status, initialization status, resilver status, I/O statistics, encryption status, deduplication status, autoreplace status, import status, special small blocks, system volume upgrade status, licensed storage capacity, current pool operation, pool status, pool health, pool size, available pool capacity, used pool capacity, pool usage percentage, available capacity percentage, pool capacity and rollback previews
return objects. Diagnostics go to stderr, and errors leave stdout empty.
info and list_snapshots return an array with one report per node. The info JSON omits license keys.

    jdss-api-tools list_disks --node 192.168.0.220 --json


<b>Commands:</b>

 <pre>clone                         	clone_existing_snapshot       	create_pool
destroy_test_pool             	scrub                         	set_scrub_scheduler
create_storage_resource       	modify_volume                 	attach_volume_to_iscsi_target
detach_volume_from_iscsi_target	detach_disk_from_pool         	remove_disk_from_pool
add_read_cache_disk           	delete_clone                  	delete_clones
delete_snapshots              	delete_clone_existing_snapshot	set_host
set_time                      	network                       	create_bond
delete_bond                   	bind_cluster                  	disconnect_cluster
add_ring                      	set_ping_nodes                	set_mirror_path
create_vip                    	start_cluster                 	stop_cluster
move                          	info                          	download_settings
list_snapshots                	shutdown                      	reboot
batch_setup                   	create_factory_setup_files    	activate
import                        	export                        	cli
initialize                    	get_destination_flag          	set_destination_flag
list_odp_tasks                	get_odp_task                  	set_odp_task_state
restart_odp_tasks             	create_volume                 	disk_health
list_disks                    	download_logs                 	list_iscsi_sessions
create_odp_task               	modify_odp_task               	create_snapshot
rollback_snapshot             	delete_volume                 	restore_settings
generate_readme               	delete_snapshot               	delete_odp_task
list_volumes                  	list_pools                    	list_shares
list_iscsi_targets            	list_iscsi_luns               	list_fc_targets
list_fc_luns                  	list_fc_groups                	list_fc_initiators
list_iscsi_initiators         	list_iscsi_portals            	list_vips
list_network_interfaces       	list_network_routes           	list_dns_servers
get_default_gateway           	list_ntp_servers              	get_timezone
get_system_time               	get_ntp_status                	get_hostname
get_server_name               	get_server_description        	get_product_version
get_serial_number             	get_license_status            	list_support_plans
list_license_extensions       	get_license_agreement         	list_cluster_nodes
list_cluster_resources        	get_cluster_status            	list_cluster_rings
list_cluster_ping_nodes       	list_cluster_remote_disk_paths	list_cluster_remote_disks
list_cluster_local_disks      	list_cluster_shared_disks     	get_cluster_ping_nodes_policy
get_cluster_node              	list_cluster_node_interfaces  	list_cluster_node_pools
get_cluster_node_pool         	list_cluster_node_fc_targets  	get_cluster_node_fc_target
get_cluster_node_interface    	get_cluster_node_status       	get_cluster_ping_node
get_cluster_remote_disk_path  	get_cluster_ring              	get_cluster_resource
get_pool                      	list_pool_disks               	get_pool_disk
list_pool_vdevs               	get_pool_vdev                 	list_pool_vdev_disks
get_pool_vdev_disk            	get_pool_scrub_status         	get_pool_scrub_schedule
get_pool_trim_status          	get_pool_initialize_status    	get_pool_resilver_status
get_pool_iostats              	get_pool_encryption_status    	get_pool_dedup_status
get_pool_autoreplace_status   	get_pool_import_status        	get_pool_special_small_blocks
get_pool_sysvol_upgrade_status	get_pool_license_storage_capacity	get_pool_operation
get_pool_status               	get_pool_health               	get_pool_size
get_pool_available            	get_pool_used                 	get_pool_usage_percent
get_pool_available_percent    	get_pool_capacity
get_pool_fragmentation        	get_pool_expand_size           	get_pool_autoexpand_status
get_pool_failmode             	get_pool_readonly_status      	get_pool_multihost_status
</pre>

<b>Commands description:</b>

 1. <b>Create clone</b> of iSCSI volume zvol00 from Pool-0 and attach to iSCSI target.

    Every time it runs, it will delete the clone created last run and re-create new one.
    So, the target exports most recent data every run.
    The example is using default password and port.
    Tools automatically recognize the volume type. If given volume is iSCSI volume,
    the clone of the iSCSI volume will be attached to iSCSI target.
    If given volume is NAS dataset, the created clone will be exported via network share.
    The example is using default password and port.

        jdss-api-tools.exe clone --pool Pool-0 --volume zvol00 --node 192.168.0.220

    By default primarycache and secondarycache is set to all. It can be disabled or set to cache metadata only:

        jdss-api-tools.exe clone --pool Pool-0 --volume zvol00 --primarycache none --secondarycache none --node 192.168.0.220
        jdss-api-tools.exe clone --pool Pool-0 --volume zvol00 --primarycache metadata --secondarycache none --node 192.168.0.220


    <b>Create clone</b> of NAS volume vol00 from Pool-0 and share via new created SMB share.

    Every time it runs, it will delete the clone created last run and re-create new one.
    So, the share exports most recent data every run. The share is invisible by default.
    The example is using default password and port and makes the share <b>visible</b> with default share name
    and primarycache set to metadata only.

        jdss-api-tools.exe clone --pool Pool-0 --volume vol00 --visible --primarycache metadata --node 192.168.0.220

    The following examples are using default password and port and make the shares <b>invisible</b>.

        jdss-api-tools.exe clone --pool Pool-0 --volume vol00 --share_name vol00_backup --node 192.168.0.220
        jdss-api-tools.exe clone --pool Pool-0 --volume vol01 --share_name vol01_backup --node 192.168.0.220


    <b>Create clone</b> of existing snapshot on iSCSI volume zvol00 from Pool-0 and attach to iSCSI target.

    The example is using password 12345 and default port.

        jdss-api-tools.exe clone_existing_snapshot --pool Pool-0 --volume zvol00 --snapshot autosnap_2018-06-07-080000 --node 192.168.0.220 --pswd 12345


    <b>Create clone</b> of existing snapshot on NAS volume vol00 from Pool-0 and share via new created SMB share.

    The example is using password 12345 and default port.

        jdss-api-tools.exe clone_existing_snapshot --pool Pool-0 --volume vol00 --snapshot autosnap_2018-06-07-080000 --node 192.168.0.220 --pswd 12345



 2. <b>Delete clone</b> of iSCSI volume zvol00 from Pool-0.

        jdss-api-tools.exe delete_clone --pool Pool-0 --volume zvol00 --node 192.168.0.220


    <b>Delete clone</b> of NAS volume vol00 from Pool-0.

        jdss-api-tools.exe delete_clone --pool Pool-0 --volume vol00 --node 192.168.0.220


    <b>Delete clone</b> of existing snapshot on iSCSI volume zvol00 from Pool-0.

    The example is using password 12345 and default port.

        jdss-api-tools.exe delete_clone_existing_snapshot --pool Pool-0 --volume zvol00 --snapshot autosnap_2018-06-07-080000 --node 192.168.0.220 --pswd 12345


    <b>Delete clone</b> of existing snapshot on NAS volume vol00 from Pool-0.

    The example is using password 12345 and default port.

        jdss-api-tools.exe delete_clone_existing_snapshot --pool Pool-0 --volume vol00 --snapshot autosnap_2018-06-07-080000 --node 192.168.0.220 --pswd 12345


 3. <b>Delete clones</b> (time-based).

    Delete clones of provided volume and pool with creation date older than provided time period.

    This example deletes clones of iSCSI zvol00 from Pool-0 with 5 seconds prompted delay, older than 2 months and 15 days.

        jdss-api-tools.exe delete_clones --pool Pool-0 --volume zvol00 --older_than 2months 15days --delay 5 --node 192.168.0.220

    The older_than option is human readable clone age written with or without spaces with following units:
    year(s),y   month(s),m   week(s),w   day(s),d   hour(s),h   minute(s),min   second(s),sec,s
    Examples:  2m15d  -> two and a half months
               3w1d12h -> three weeks, one day and twelf hours
               2hours30min -> two and a half hours
               2hours 30min -> two and a half hours (with space between)

    <b>Delete all (older_than 0 seconds) clones</b> of NAS volume vol00 from Pool-0.

        jdss-api-tools.exe delete_clones --pool Pool-0 --volume vol00 --older_than 0seconds --delay 1 --node 192.168.0.220

    In order to delete all clones, the older_than must be zero.
    If the older_than option is missing, nothing will be deleted.


 4. <b>Delete snapshots</b> (time-based).

    Delete snapshots of provided volume and pool with creation date older than provided time period.

    This example deletes snapshots of iSCSI zvol00 from Pool-0 with 1 seconds prompted delay, older than 2 months and 15 days.

        jdss-api-tools.exe delete_snapshots --pool Pool-0 --volume zvol00 --older_than 2months 15days --delay 1 --node 192.168.0.220

    The older_than option is human readable clone age written with or without spaces with following units:
    year(s),y   month(s),m   week(s),w   day(s),d   hour(s),h   minute(s),min   second(s),sec,s
    Examples:  2m15d  -> two and a half months
               3w1d12h -> three weeks, one day and twelf hours
               2hours30min -> two and a half hours
               2hours 30min -> two and a half hours (with space between)

    <b>Delete all (older_than 0 seconds) snapshots</b> of NAS volume vol00 from Pool-0.

        jdss-api-tools.exe delete_snapshots --pool Pool-0 --volume vol00 --older_than 0seconds --delay 1 --node 192.168.0.220

    In order to delete all snapshots, the older_than must be zero.
    If the older_than option is missing, nothing will be deleted.


 5. <b>Create pool</b> on single node or cluster with single JBOD:

    Pool-0 with 2 * raidz1 (3 disks) total 6 disks.

    Command create_pool creates data-groups only and use disks within provided disk_size_range,

        jdss-api-tools.exe create_pool --pool Pool-0 --vdevs 2 --vdev raidz1 --vdev_disks 3 --disk_size_range 900GB 2TB --node 192.168.0.220

    if disk_size_range is omitted it takes disks with size near to avarage-disks-size. Default size difference is 5GB.

        jdss-api-tools.exe create_pool --pool Pool-0 --vdevs 2 --vdev raidz1 --vdev_disks 3 --node 192.168.0.220

    The default size difference of 5GB can be changed with tolerance option.

        jdss-api-tools.exe create_pool --pool Pool-0 --vdevs 2 --vdev raidz1 --vdev_disks 3 --tolerance 50GB --node 192.168.0.220


    <b>Create pool</b> on Metro Cluster with single JBOD with 4-way mirrors:

    Pool-0 with 2 * mirrors (4 disks) total 8 disks.

        jdss-api-tools.exe create_pool --pool Pool-0 --vdevs 2 --vdev mirror --vdev_disks 4 --node 192.168.0.220


    <b>Create pool</b> with raidz2 (4 disks each) over 4 JBODs with 60 HDD each.

    Every raidz2 vdev consists of disks from all 4 JBODs. An interactive menu will be started.
    In order to read disks, POWER-ON single JBOD only. Read disks selecting "0" for the first JBOD.
    Next, POWER-OFF the first JBOD and POWER-ON the second one. Read disks of the second JBOD selecting "1".
    Repeat the procedure until all disks from all JBODs are read. Finally, create the pool selecting "args_count" from the menu.

        jdss-api-tools.exe create_pool --pool Pool-0 --jbods 4 --vdevs 60 --vdev raidz2 --vdev_disks 4 --node 192.168.0.220


 6. <b>Destroy TEST pool</b>:

    The destroy_test_pool command deletes a test pool. The word "TEST" must be included in the pool name.

        jdss-api-tools.exe destroy_test_pool --pool Pool-TEST --node 192.168.0.220


 7. <b>Import pool</b>:

    Get list of pools available for import:

        jdss-api-tools.exe import --node 192.168.0.220

    Import pool Pool-0:

        jdss-api-tools.exe import --pool Pool-0 --node 192.168.0.220

    Import pool Pool-0 with force option.
    Forces import, even if the pool appears to be potentially active.

        jdss-api-tools.exe import --pool Pool-0 --force --node 192.168.0.220

    Forced import of Pool-0 with missing write-log device.

        jdss-api-tools.exe import --pool Pool-0 --force --ignore_missing_write_log --node 192.168.0.220

    Forced import of Pool-0 in recovery mode for a non-importable pool.
    Attempt to return the pool to an importable state by discarding the last few transactions.
    Not all damaged pools can be recovered by using this option.
    If successful, the data from the discarded transactions is irretrievably lost.

        jdss-api-tools.exe import --pool Pool-0 --force --recovery_import --node 192.168.0.220

    Forced import of Pool-0 in recovery mode and missing write-log device.

        jdss-api-tools.exe import --pool Pool-0 --force --recovery_import --ignore_missing_write_log --node 192.168.0.220

    Forced import of Pool-0 in recovery mode and ignore unfinished resilver.

        jdss-api-tools.exe import --pool Pool-0 --force --recovery_import --ignore_unfinished_resilver --node 192.168.0.220


 8. <b>Export pool</b>:

    Export pools. If the node belongs to cluster, export given pool in cluster.

        jdss-api-tools.exe export --pool Pool-0 --node 192.168.0.220
        jdss-api-tools.exe export --pool Pool-0 Pool-1 Pool-2 --node 192.168.0.220

    Export with optional 5 seconds delay.

        jdss-api-tools.exe export --pool Pool-0 --delay 5 --node 192.168.0.220


 9. <b>Shutdown</b> three JovianDSS servers using default port but non default password,

        jdss-api-tools.exe --pswd password shutdown --nodes 192.168.0.220 192.168.0.221 192.168.0.222

    or with IP range syntax "..".

        jdss-api-tools.exe --pswd password shutdown --node 192.168.0.220..222

    Shutdown with optional 10 seconds delay.

        jdss-api-tools.exe shutdown --delay 10 --node 192.168.0.220


10. <b>Reboot</b> single JovianDSS server.

        jdss-api-tools.exe reboot --node 192.168.0.220

    Forced reboot with optional 10 seconds delay.

        jdss-api-tools.exe reboot --force --delay 10 --node 192.168.0.220

    The forced reboot can be used as hard-reset equivalent for deployment tests.
    NOTE: The shutdown command does not support forced option.
    Please use reboot command if hard-reset equivalent is required.


11. <b>Set host name</b> to "node220", server name to "server220" and server description to "jdss220".

        jdss-api-tools.exe set_host --host node220 --server server220 --description jdss220 --node 192.168.0.220


12. <b>Set timezone and NTP-time</b> with default NTP servers.

        jdss-api-tools.exe set_time --timezone America/New_York --node 192.168.0.220
        jdss-api-tools.exe set_time --timezone America/Chicago --node 192.168.0.220
        jdss-api-tools.exe set_time --timezone America/Los_Angeles --node 192.168.0.220
        jdss-api-tools.exe set_time --timezone Asia/Tokyo --node 192.168.0.220
        jdss-api-tools.exe set_time --timezone Europe/Amsterdam --node 192.168.0.220
        jdss-api-tools.exe set_time --timezone Europe/Berlin --node 192.168.0.220

    Set NTP servers only.

        jdss-api-tools.exe set_time --ntp_servers 0.pool.ntp.org 1.pool.ntp.org --node 192.168.0.220


13. <b>Set new IP settings</b> for eth0 and set gateway-IP and set eth0 as default gateway.

    Missing netmask option will set default 255.255.255.0.

        jdss-api-tools.exe network --nic eth0 --new_ip 192.168.0.80 --new_gw 192.168.0.1 --node 192.168.0.220

    Setting new DNS only,

        jdss-api-tools.exe network --new_dns 192.168.0.1 --node 192.168.0.220

    or with 2 DNS servers.

        jdss-api-tools.exe network --new_dns 192.168.0.1 192.168.100.254 --node 192.168.0.220

    Setting new gateway only. The default gateway will be set automatically.

        jdss-api-tools.exe network --nic eth0 --new_gw 192.168.0.1 --node 192.168.0.220


14. <b>Create bond</b> examples. Bond types: balance-rr, active-backup.

    Default = active-backup.

        jdss-api-tools.exe create_bond --bond_nics eth0 eth1 --new_ip 192.168.0.80 --node 192.168.0.80
        jdss-api-tools.exe create_bond --bond_nics eth0 eth1 --new_ip 192.168.0.80 --new_gw 192.168.0.1 --node 192.168.0.80
        jdss-api-tools.exe create_bond --bond_nics eth0 eth1 --bond_type active-backup --new_ip 192.168.0.80 --new_gw 192.168.0.1 --node 192.168.0.80


15. <b>Delete bond</b>.

        jdss-api-tools.exe delete_bond --nic bond0 --node 192.168.0.80


16. <b>Bind cluster</b>. Bind node-b (192.168.0.81) with node-a (192.168.0.80).

    RESTapi user = admin, RESTapi password = password, node-b GUI password = admin.

        jdss-api-tools.exe bind_cluster --user admin --pswd password --bind_node_password admin --node 192.168.0.80 192.168.0.81


17. <b>Disconnect cluster</b>. Disconnect (Un-Bind) cluster nodes: node-a (192.168.0.80), node-b (192.168.0.81).

    After disconnect command is completed, the cluster setup is deleted.
    The disconnect can be done while cluster is running in production,
    as after disconnect both cluster nodes will continue to run all services as single nodes.
    Before disconnect it is recommended to take screenshots of the cluster configuration,
    so it will be easy to bind both nodes back.

    RESTapi user = admin, RESTapi password = password, node-b GUI password = admin.

        jdss-api-tools.exe disconnect_cluster --user admin --pswd password --bind_node_password admin --nodes 192.168.0.80 192.168.0.81

    If user and passwords are set to “admin”, the credential options can be omitted:
    
        jdss-api-tools.exe disconnect_cluster --nodes 192.168.0.80 192.168.0.81


18. <b>Add ring</b>. Add second ring to the cluster.

    RESTapi user = admin, RESTapi password = password, node-b GUI password = admin.
    The second ring to be set on bond2 on first node and also on bond2 on the second cluster node.

        jdss-api-tools.exe add_ring --user admin --pswd password --bind_node_password admin --ring_nics bond2 bond2 --node 192.168.0.80

    Same, but using default user & password.

        jdss-api-tools.exe add_ring --ring_nics bond2 bond2 --node 192.168.0.80


19. <b>Set HA-cluster ping nodes</b>.

    RESTapi user = administrator, RESTapi password = password, netmask = 255.255.0.0.

        jdss-api-tools.exe set_ping_nodes --user administrator --pswd password --netmask 255.255.0.0 --ping_nodes 192.168.0.240 192.168.0.241 192.168.0.242 --node 192.168.0.80

    Same, but with defaults: user = admin, password = admin, netmask = 255.255.255.0.

        jdss-api-tools.exe set_ping_nodes --ping_nodes 192.168.0.240 192.168.0.241 192.168.0.242 --node 192.168.0.80


20. <b>Set HA-cluster mirror path</b>. Please enter space separated NICs, the first NIC must be from the same node as the specified access IP.

        jdss-api-tools.exe set_mirror_path --mirror_nics eth4 eth4 --node 192.168.0.82


21. <b>Create VIP (Virtual IP)</b> examples.

        jdss-api-tools.exe create_vip --pool Pool-0 --vip_name vip21 --vip_nics eth2 eth2 --vip_ip 192.168.21.100 --vip_mask 255.255.0.0 --node 192.168.0.80
        jdss-api-tools.exe create_vip --pool Pool-0 --vip_name vip31 --vip_nics eth2 --vip_ip 192.168.31.100 --node 192.168.0.80

    If cluster is configured both vip_nics must be provided.
    With single node (no cluster) only first vip_nic specified will be used.
    The second vip_nic (if specified) will be ignored.
    Default vip_mask = 255.255.255.0.


22. <b>Start HA-cluster</b>. Please enter first node IP address only.

        jdss-api-tools.exe start_cluster --node 192.168.0.82


23. <b>Stop HA-cluster</b>. Please enter first node IP address only.

        jdss-api-tools.exe stop_cluster --node 192.168.0.82


24. <b>Move (failover)</b> given pool.

    The current active node of given pool will be found and pool will be moved to passive node
    with optional delay in seconds.

        jdss-api-tools.exe move --pool Pool-0 --delay 120 --node 192.168.0.82


25. <b>Create storage resource</b>. Creates iSCSI target with volume (zvol) or SMB/NFS share with dataset.

    Defaults are: size = 1TB, blocksize = 16KB, recordsize = 1MB, provisioning = thin, volume = auto, target = auto, share_name = auto.
    The blocksize or recordsize can be: 4KB, 8KB, 16KB, 32KB, 64KB, 128KB, 256KB, 512KB, 1MB.

    Example for iSCSI target with specified volume, target, size, blocksize and provisioning.

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type iscsi --volume zvol00 --target iqn.2018-09:target0 --size 1TB --blocksize 64KB --provisioning thin --node 192.168.0.220

    If cluster name is specified, it will be used in the target name. Next examples will create both the same target name.

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type iscsi --cluster ha-00 --node 192.168.0.220
        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type iscsi --volume zvol00 --target iqn.2018-09:target0 --cluster ha-00 --node 192.168.0.220

    With missing --target argument, it will produce auto-target name based on the host name.

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type iscsi --node 192.168.0.220

    By default primarycache and secondarycache is set to all. It can be disabled or set to cache metadata only:

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type iscsi --primarycache metadata --secondarycache none --node 192.168.0.220

    If sync (Write Cache sync requests) is not provided the default is set, which is "always" for zvols and "standard" for datasets. Here the sync is set to "disabled".

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type iscsi --sync disabled --cluster ha-00 --node 192.168.0.220

    Example for SMB share with dataset, using defaults (volume = auto, share_name = auto, sync = standard).

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type smb --node 192.168.0.220

    Example for SMB share with dataset, using specified volume, recordsize, sync and share_name.

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type smb --volume vol00 --recordsize 128KB --sync always --share_name data --node 192.168.0.220

    Example with specified quota and reservation.

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type smb --quota 100GB --reservation 50GB --node 192.168.0.220

    Example for multi-resource with --quantity option, starting consecutive number from zero (default),

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type iscsi --quantity 5 --node 192.168.0.220
        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type smb nfs --quantity 5 --node 192.168.0.220

    and multi-resource with --quantity option, but starting consecutive number with 50 and increment 10.

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type iscsi --quantity 5 --start_with 10 --increment 10 --node 192.168.0.220
        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type smb nfs --quantity 5 --start_with 10 --increment 10 --node 192.168.0.220

    To attach more than single zvol to a target, use --zvols_per_target option.
    This example will create 3 targets with 2 zvols each with following auto-numbering:
    (vol 10,target 10),(vol 11,target 10),(vol 12,target 11),(vol 13,target 11),(vol 14,target 12),(vol 15,target 12).

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type iscsi --quantity 3 --start_with 10 --zvols_per_target 2 --node 192.168.0.220

    This example will create 2 targets with 4 volumes each with following auto-numbering:
    (vol 100,target 100),(vol 101,target 100),(vol 102,target 100),(vol 103,target 100),
    (vol 200,target 200),(vol 201,target 200),(vol 202,target 200),(vol 203,target 200).

        jdss-api-tools.exe create_storage_resource --pool Pool-0 --storage_type iscsi --quantity 2 --start_with 100 --increment 100 --zvols_per_target 4 --node 192.168.0.220


26. <b>Modify volumes settings</b>. Modifiy volume (SAN) or dataset (NAS) setting.

    Current version modify only: Write cache logging (sync) settings, quota and reservation for datasets (NAS)
    and volume size for volumes (SAN).

        jdss-api-tools.exe modify_volume --pool Pool-0 --volume zvol00 --sync always --node 192.168.0.220
        jdss-api-tools.exe modify_volume --pool Pool-0 --volume zvol00 --sync disabled --node 192.168.0.220

        jdss-api-tools.exe modify_volume --pool Pool-0 --volume vol00 --sync always --node 192.168.0.220
        jdss-api-tools.exe modify_volume --pool Pool-0 --volume vol00 --sync standard --node 192.168.0.220
        jdss-api-tools.exe modify_volume --pool Pool-0 --volume vol00 --sync disabled --node 192.168.0.220

    Modify quota and reservation.

        jdss-api-tools.exe modify_volume --pool Pool-0 --volume vol00 --quota 200GB --reservation 80GB --node 192.168.0.220

    Modify SAN volume size in human readable format i.e. 100GB, 1TB, etc.
    New size must be bigger than current size, but not bigger than double of current size.

        jdss-api-tools.exe modify_volume --pool Pool-0 --volume zvol00 --new_size 1024 GB --node 192.168.0.220


27. <b>Attach volume to iSCSI target</b>.

        jdss-api-tools.exe attach_volume_to_iscsi_target --pool Pool-0 --volume zvol00 --target iqn.2019-06:ha-00.target0 --node 192.168.0.220


28. <b>Detach volume from iSCSI target</b>.

        jdss-api-tools.exe detach_volume_from_iscsi_target --pool Pool-0 --volume zvol00 --target iqn.2019-06:ha-00.target0 --node 192.168.0.220


29. <b>Detach disk from pool</b>.

    Detach disk from pool works with mirrored vdevs
    or with disks in raidz vdevs which are during or stopped replace process.

        jdss-api-tools.exe detach_disk_from_pool --pool Pool-0 --disk_wwn wwn-0x5000c5008574a736 --node 192.168.0.220


30. <b>Remove (delete) disk from pool</b>.

    Only spare, single log and cache disks can be removed from pool.

        jdss-api-tools.exe remove_disk_from_pool --pool Pool-0 --disk_wwn wwn-0x5000c5008574a736 --node 192.168.0.220


31. <b>Add read cache disk to pool</b>.

    Only single read cache disk can be add a time.

        jdss-api-tools.exe add_read_cache_disk --pool Pool-0 --disk_wwn wwn-0x5000c5008574a736 --node 192.168.0.220


32. <b>Scrub</b> start|stop|status.

    Scrub all pools. If the node belongs to cluster, scrub all pools in cluster.

        jdss-api-tools.exe scrub --node 192.168.0.220

    Scrub on specified pools only.

        jdss-api-tools.exe scrub --pool Pool-0 --node 192.168.0.220
        jdss-api-tools.exe scrub --pool Pool-0 Pool-1 Pool-2 --node 192.168.0.220

    Stop scrub on all pools.

        jdss-api-tools.exe scrub --scrub_action stop --node 192.168.0.220

    Scrub status on all pools.

        jdss-api-tools.exe scrub --scrub_action status --node 192.168.0.220


33. <b>Set scrub scheduler</b>.

    By default the command searches all pools on node or cluster (if configured) and set default schedule: every month at 0:15 AM.
    Every pool will be set on different month day.

        jdss-api-tools.exe set_scrub_scheduler --node 192.168.0.220

    Set default schedule on Pool-0 and Pool-1 only.

        jdss-api-tools.exe set_scrub_scheduler --pool Pool-0 Pool-1 --node 192.168.0.220

    Set schedule every week on Monday at 1:10 AM on Pool-0 only.

        jdss-api-tools.exe set_scrub_scheduler --pool Pool-0 --day_of_the_month * --day_of_the_week 1 --hour 1 --minute 10 --node 192.168.0.220

    Set schedule every day at 2:30 AM on Pool-0 only.

        jdss-api-tools.exe set_scrub_scheduler --pool Pool-0 --day_of_the_month * --hour 2 --minute 30 --node 192.168.0.220

    Set schedule every second day at 21:00 (9:00 PM) on Pool-0 only.

        jdss-api-tools.exe set_scrub_scheduler --pool Pool-0 --day_of_the_month */2 --hour 21 --minute 0 --node 192.168.0.220

    <b>TIP:</b>
    Quick schedule params check via browser on <b>Pool-0</b> on <b>192.168.0.220</b>:

     <b>https:</b>//<b>192.168.0.220</b>:82/api/v3/pools/<b>Pool-0</b>/scrub/scheduler


34. <b>Get Destination Flag</b>.

    Show whether the ODP destination flag is enabled or disabled for a zvol or NAS dataset.
    The command detects the resource type from the pool and volume name.

        jdss-api-tools.exe get_destination_flag --pool Pool-0 --volume vol01 --node 192.168.0.220


35. <b>Set Destination Flag</b>.

    Enable or disable the ODP destination flag for a zvol or NAS dataset. The command detects the
    resource type and reads the flag again to verify the change.

        jdss-api-tools.exe set_destination_flag --pool Pool-0 --volume vol01 --destination_flag enable --node 192.168.0.220
        jdss-api-tools.exe set_destination_flag --pool Pool-0 --volume vol01 --destination_flag disable --node 192.168.0.220

    Disabling uses the REST API v4 `/detach` endpoint to detach the resource from ODP.
    The source can no longer send backups to that resource after detachment.


36. <b>Initialize</b> start|cancel|suspend.

    Initialize all pools. If the node belongs to cluster, initialize all pools in cluster.

        jdss-api-tools.exe initialize --node 192.168.0.220

    Initialize on specified pools only.

        jdss-api-tools.exe initialize --pool Pool-0 --node 192.168.0.220
        jdss-api-tools.exe initialize --pool Pool-0 Pool-1 Pool-2 --node 192.168.0.220

    Stop initialize scrub on all pools.

        jdss-api-tools.exe initialize --initialize_action cancel --node 192.168.0.220

    Suspend initialize on all pools.

        jdss-api-tools.exe initialize --initialize_action suspend --node 192.168.0.220


    Note: The pool initialize function requires up30 or newer. The initialize progress can be checked in inspect or logs.

   
37. <b>Generate factory setup files for batch setup</b>.

    It creates and overwrites (if previously created) batch setup files.
    Setup files need to be edited and changed to required setup accordingly.
    For single node setup single node ip address can be specified.
    For cluster, both cluster nodes ip addresses, so it will create setup file for every node.

        jdss-api-tools.exe create_factory_setup_files --nodes 192.168.0.80 192.168.0.81
        jdss-api-tools.exe create_factory_setup_files --nodes 192.168.0.80 192.168.0.81 --ping_nodes 192.168.0.30 192.168.0.40 --mirror_nics bond1 bond1
        jdss-api-tools.exe create_factory_setup_files --nodes 192.168.0.80..81 --ping_nodes 192.168.0.30 192.168.0.40 --mirror_nics eth4 eth4 --new_gw 192.168.0.1 --new_dns 192.168.0.1


38. <b>Execute factory setup files for batch setup</b>.

    This example runs setup for nodes 192.168.0.80 and 192.168.0.81.
    Both nodes need to be fresh rebooted with factory defaults: eth0 = 192.168.0.220.
    First only one node must be started. Once booted, the RESTapi must be enabled via GUI.
    The batch setup will start to configure first node.
    Now, the second node can be booted.
    Once the second node is up, the RESTapi must also be enabled via GUI.

        jdss-api-tools.exe batch_setup --setup_files api_setup_single_node_80.txt api_setup_single_node_81.txt api_setup_cluster_80.txt
        jdss-api-tools.exe batch_setup --setup_files api_test_cluster_80.txt


39. <b>Product activation</b>.

        jdss-api-tools.exe activate --online --node 192.168.0.220

    Sends online Product Activation request.
        On-line activation requires an internet connection.
    Note: The off-line activation is not implemented yet.


40. <b>Download current system settings</b>.

        jdss-api-tools.exe download_settings --directory C:\Downloads --nodes 192.168.0.220 192.168.0.221

    It generates current system settings and download to provided directory.
    More than one node is supported. If the --directory option is missing,
    the settings file will be saved in the current directory.

        jdss-api-tools.exe download_settings --keep_settings --node 192.168.0.220

    The just generated and downloaded settings are NOT preserved in the storage node by default.
    The just generated and downloaded settings will be preserved if --keep_settings option is provided.


41. <b>Print system info</b>.

        jdss-api-tools.exe info --node 192.168.0.220
        jdss-api-tools.exe info --json --node 192.168.0.220

    The info command lists system information together with only the most recent snapshots.
    In order to list all snapshots use --all_snapshots option,

        jdss-api-tools.exe info --all_snapshots --node 192.168.0.220

    or just --all.

        jdss-api-tools.exe info --all --node 192.168.0.220


42. <b>Print only snapshot info</b>.

        jdss-api-tools.exe list_snapshots --node 192.168.0.220
        jdss-api-tools.exe list_snapshots --json --node 192.168.0.220

    The list_snapshots command lists only the most recent snapshots.
    In order to list all snapshots use --all_snapshots option,
    In order to list all dataset (NAS) snapshots use --all_dataset_snapshots option,
    In order to list all zvol (SAN) snapshots use --all_zvol_snapshots option,

        jdss-api-tools.exe list_snapshots --all_snapshots --node 192.168.0.220
        jdss-api-tools.exe list_snapshots --all_dataset_snapshots --node 192.168.0.220
        jdss-api-tools.exe list_snapshots --all_zvol_snapshots --node 192.168.0.220


    Note: If you want complete system information, please use the info command instead.


43. <b>Enable/disable CLI access</b>.

        jdss-api-tools.exe cli --enable  --node 192.168.0.220
        jdss-api-tools.exe cli --disable --node 192.168.0.220

    The cli --enable will set default password "admin" and default port 22223

44. <b>List ODP tasks</b>.

    Show configured tasks on the specified node, including their enabled state and retention plans.

        jdss-api-tools.exe list_odp_tasks --node 192.168.0.220


45. <b>Get ODP task</b>.

    Show the complete task configuration as formatted JSON. Use the task name from list_odp_tasks.

        jdss-api-tools.exe get_odp_task --task_name Pool-0/vol01 --node 192.168.0.220



46. <b>Set ODP task state</b>.

    Enable or disable one ODP task, or all ODP tasks on the specified node.
    The command reads the task configuration again to verify the requested state.
    Enabling all tasks also enables tasks that were previously disabled.

        jdss-api-tools.exe set_odp_task_state --task_name Pool-0/vol01 --state disable --node 192.168.0.220
        jdss-api-tools.exe set_odp_task_state --task_name Pool-0/vol01 --state enable --node 192.168.0.220
        jdss-api-tools.exe set_odp_task_state --all --state disable --node 192.168.0.220
        jdss-api-tools.exe set_odp_task_state --all --state enable --node 192.168.0.220


47. <b>Restart ODP tasks</b>.

    Restart all ODP tasks on the specified node using the REST API restart operation.

        jdss-api-tools.exe restart_odp_tasks --all --node 192.168.0.220


48. <b>Create volume without export</b>.

    Create a zvol or NAS dataset on the specified node without exporting it.
    For zvols, use --size, --blocksize and --provisioning. For datasets, use
    --recordsize, --quota and --reservation.

        jdss-api-tools.exe create_volume --type zvol --pool Pool-0 --volume zvol01 --size 1GB --node 192.168.0.220
        jdss-api-tools.exe create_volume --type dataset --pool Pool-0 --volume vol01 --recordsize 128KB --node 192.168.0.220


49. <b>Read disk SMART data</b>.

    Show the last reported SMART result for each disk, including any SMART read error.
    Use --disk_id with an ID from the list to display the full SMART data as JSON.

        jdss-api-tools.exe disk_health --node 192.168.0.220
        jdss-api-tools.exe disk_health --node 192.168.0.220 --disk_id wwn-0x5000039fdadcc2f6


50. <b>List disks</b>.

    List disks with device name, model, serial number, size and disk ID.
    Copy a disk ID from the table into disk_health --disk_id to read its SMART details.

        jdss-api-tools.exe list_disks --node 192.168.0.220


51. <b>Download logs</b>.

    Download the node's log package to --directory, or to the current directory if omitted.
    The filename includes the node IP address. The extension follows the archive format.

        jdss-api-tools.exe download_logs --node 192.168.0.220 --directory Downloads


52. <b>List iSCSI sessions</b>.

    List active iSCSI sessions for a pool, or for a single target in that pool.
    Use --target with the full target name to limit the results.

        jdss-api-tools.exe list_iscsi_sessions --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe list_iscsi_sessions --node 192.168.0.220 --pool Pool-0 --target iqn.2019-06:ha-00.target0


53. <b>Create ODP task</b>.

    Create an ODP task with one source and one destination. Use pool/resource names.
    A remote destination can be written as IP:PORT/pool/resource.
    Quote the retention plans. By default, --retention applies to both resources.
    Use --retention_dst to set a different plan for the destination.
    The destination must already be marked for ODP. The saved configuration is printed as JSON.

        jdss-api-tools.exe create_odp_task --node 192.168.0.220 --source Pool-0/vol01 --destination Pool-1/vol01-backup --retention "1day=>1hour"
        jdss-api-tools.exe create_odp_task --node 192.168.0.220 --source Pool-0/vol01 --destination Pool-1/vol01-backup --retention "1day=>1hour" --retention_dst "3days=>6hours"


54. <b>Modify ODP task retention</b>.

    Change the source plan with --retention, the destination plan with --retention_dst, or both.
    If the task has multiple destinations, use --destination to select an existing destination.
    Quote the retention plans. The saved configuration is printed as JSON.

        jdss-api-tools.exe modify_odp_task --node 192.168.0.220 --task_name Pool-0/vol01 --retention "1day=>1hour" --retention_dst "3days=>6hours"


55. <b>Create a named snapshot</b>.

    Create a named snapshot of a zvol or NAS dataset. The resource type is detected automatically.

        jdss-api-tools.exe create_snapshot --node 192.168.0.220 --pool Pool-0 --volume zvol01 --snapshot before-upgrade
        jdss-api-tools.exe create_snapshot --node 192.168.0.220 --pool Pool-0 --volume vol01 --snapshot before-upgrade


56. <b>Preview or perform a snapshot rollback</b>.

    Preview which snapshots and clones would be affected by a rollback.
    Show the counts reported by REST API and names when they can be matched to those counts.
    Use --preview for a read-only estimate or --confirm to perform the rollback.
    A confirmed rollback can discard newer snapshots, clones and changes to the resource.
    For NAS datasets, the rollback request asks the node to keep existing shares.

        jdss-api-tools.exe rollback_snapshot --preview --node 192.168.0.220 --pool Pool-0 --volume vol01 --snapshot before-upgrade
        jdss-api-tools.exe rollback_snapshot --confirm --node 192.168.0.220 --pool Pool-0 --volume vol01 --snapshot before-upgrade


57. <b>Delete a volume</b>.

    Delete the named zvol or NAS dataset. This operation requires --confirm.
    The command refuses to delete resources with snapshots and does not request recursive deletion.
    It checks the pool's resource list after deletion.

        jdss-api-tools.exe delete_volume --node 192.168.0.220 --pool Pool-0 --volume zvol01 --confirm
        jdss-api-tools.exe delete_volume --node 192.168.0.220 --pool Pool-0 --volume vol01 --confirm


58. <b>Restore settings from backup</b>.

    Restore a local .cnf backup on one node. Choose --scope system, storage or both.
    This operation changes the node configuration and requires --confirm.
    The uploaded backup remains available on the node.

        jdss-api-tools.exe restore_settings --node 192.168.0.220 --settings_file backup.cnf --scope system --confirm
        jdss-api-tools.exe restore_settings --node 192.168.0.220 --settings_file backup.cnf --scope storage --confirm
        jdss-api-tools.exe restore_settings --node 192.168.0.220 --settings_file backup.cnf --scope both --confirm


59. <b>Generate README</b>.

    Generate README.md from the CLI help in the specified directory.
    This command overwrites README.md in that directory.

        jdss-api-tools.exe generate_readme --directory .


60. <b>Delete a named snapshot</b>.

    Delete one named snapshot of a zvol or NAS dataset. The resource type is detected automatically.
    This operation requires --confirm and does not request recursive deletion.

        jdss-api-tools.exe delete_snapshot --node 192.168.0.220 --pool Pool-0 --volume zvol01 --snapshot before-upgrade --confirm
        jdss-api-tools.exe delete_snapshot --node 192.168.0.220 --pool Pool-0 --volume vol01 --snapshot before-upgrade --confirm


61. <b>Delete an ODP task</b>.

    Delete one ODP replication task by its full name. This operation requires --confirm.
    Use list_odp_tasks to find the task name. The command checks the list after deletion.

        jdss-api-tools.exe delete_odp_task --node 192.168.0.220 --task_name Pool-0/vol01 --confirm

#######################################################################################

62. <b>List volumes</b>.

    List zvols and NAS datasets in one pool. Use --json to return an array with sizes in bytes.

        jdss-api-tools.exe list_volumes --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe list_volumes --node 192.168.0.220 --pool Pool-0 --json

63. <b>List pools</b>.

    List pools on one node with their health, size and available capacity.
    Use --json to return an array with capacities in bytes.

        jdss-api-tools.exe list_pools --node 192.168.0.220
        jdss-api-tools.exe list_pools --node 192.168.0.220 --json

64. <b>List shares</b>.

    List NAS shares in one pool with their dataset paths and SMB and NFS status.
    Use --json to return an array.

        jdss-api-tools.exe list_shares --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe list_shares --node 192.168.0.220 --pool Pool-0 --json

65. <b>List iSCSI targets</b>.

    List iSCSI targets and their pools on one node. Use --json to return an array.

        jdss-api-tools.exe list_iscsi_targets --node 192.168.0.220
        jdss-api-tools.exe list_iscsi_targets --node 192.168.0.220 --json

66. <b>List iSCSI LUNs</b>.

    List iSCSI LUNs with their pools, targets, LUN numbers and zvol names.
    Use --json to return an array.

        jdss-api-tools.exe list_iscsi_luns --node 192.168.0.220
        jdss-api-tools.exe list_iscsi_luns --node 192.168.0.220 --json

67. <b>List Fibre Channel targets</b>.

    List Fibre Channel target ports on one node, including WWN, alias and status.
    Use --json to return an array.

        jdss-api-tools.exe list_fc_targets --node 192.168.0.220
        jdss-api-tools.exe list_fc_targets --node 192.168.0.220 --json

68. <b>List Fibre Channel LUNs</b>.

    List Fibre Channel LUN mappings by pool and FC group on one node.
    Use --json to return an array.

        jdss-api-tools.exe list_fc_luns --node 192.168.0.220
        jdss-api-tools.exe list_fc_luns --node 192.168.0.220 --json

69. <b>List Fibre Channel groups</b>.

    List Fibre Channel groups by pool with their aliases and active status.
    Use --json to return an array.

        jdss-api-tools.exe list_fc_groups --node 192.168.0.220
        jdss-api-tools.exe list_fc_groups --node 192.168.0.220 --json

70. <b>List Fibre Channel initiators</b>.

    List configured Fibre Channel initiators by pool on one node, with their WWNs and aliases.
    Use --json to return an array.

        jdss-api-tools.exe list_fc_initiators --node 192.168.0.220
        jdss-api-tools.exe list_fc_initiators --node 192.168.0.220 --json

71. <b>List iSCSI initiators</b>.

    List iSCSI initiators with active sessions on one node and the targets they are connected to.
    Use --json to return an array.

        jdss-api-tools.exe list_iscsi_initiators --node 192.168.0.220
        jdss-api-tools.exe list_iscsi_initiators --node 192.168.0.220 --json

72. <b>List iSCSI portals</b>.

    List configured iSCSI target portal bindings by pool, with assigned virtual IP addresses.
    Targets without a virtual IP restriction are shown as unrestricted.
    Use --json to return an array.

        jdss-api-tools.exe list_iscsi_portals --node 192.168.0.220
        jdss-api-tools.exe list_iscsi_portals --node 192.168.0.220 --json

73. <b>List virtual IPs</b>.

    List configured virtual IP addresses by pool on one node. Use --json to return an array.

        jdss-api-tools.exe list_vips --node 192.168.0.220
        jdss-api-tools.exe list_vips --node 192.168.0.220 --json

74. <b>List network interfaces</b>.

    List network interfaces on one node with their type, IP address, netmask, MAC address and operational state.
    Use --json to return an array.

        jdss-api-tools.exe list_network_interfaces --node 192.168.0.220
        jdss-api-tools.exe list_network_interfaces --node 192.168.0.220 --json

75. <b>List network routes</b>.

    List configured static routes on one node with their destination, netmask, gateway and interface.
    Use --json to return an array.

        jdss-api-tools.exe list_network_routes --node 192.168.0.220
        jdss-api-tools.exe list_network_routes --node 192.168.0.220 --json

76. <b>List DNS servers</b>.

    List configured DNS server addresses on one node in configuration order.
    Use --json to return an array of addresses.

        jdss-api-tools.exe list_dns_servers --node 192.168.0.220
        jdss-api-tools.exe list_dns_servers --node 192.168.0.220 --json

77. <b>Get default gateway</b>.

    Show the default gateway interface and address on one node.
    Use --json to return an object.

        jdss-api-tools.exe get_default_gateway --node 192.168.0.220
        jdss-api-tools.exe get_default_gateway --node 192.168.0.220 --json

78. <b>List NTP servers</b>.

    List configured NTP servers on one node in configuration order.
    Use --json to return an array of server names or addresses.

        jdss-api-tools.exe list_ntp_servers --node 192.168.0.220
        jdss-api-tools.exe list_ntp_servers --node 192.168.0.220 --json

79. <b>Get time zone</b>.

    Show the configured time zone on one node. Use --json to return an object.

        jdss-api-tools.exe get_timezone --node 192.168.0.220
        jdss-api-tools.exe get_timezone --node 192.168.0.220 --json

80. <b>Get system time</b>.

    Show the current system time on one node in UTC. Use --json to return an object.

        jdss-api-tools.exe get_system_time --node 192.168.0.220
        jdss-api-tools.exe get_system_time --node 192.168.0.220 --json

81. <b>Get NTP status</b>.

    Show whether the NTP daemon is enabled on one node. Use --json to return an object.

        jdss-api-tools.exe get_ntp_status --node 192.168.0.220
        jdss-api-tools.exe get_ntp_status --node 192.168.0.220 --json

82. <b>Get host name</b>.

    Show the configured host name on one node. Use --json to return an object.

        jdss-api-tools.exe get_hostname --node 192.168.0.220
        jdss-api-tools.exe get_hostname --node 192.168.0.220 --json

83. <b>Get server name</b>.

    Show the configured server name on one node. Use --json to return an object.

        jdss-api-tools.exe get_server_name --node 192.168.0.220
        jdss-api-tools.exe get_server_name --node 192.168.0.220 --json

84. <b>Get server description</b>.

    Show the configured server description on one node. Use --json to return an object.

        jdss-api-tools.exe get_server_description --node 192.168.0.220
        jdss-api-tools.exe get_server_description --node 192.168.0.220 --json

85. <b>Get product version</b>.

    Show the JovianDSS software version on one node. Use --json to return an object.

        jdss-api-tools.exe get_product_version --node 192.168.0.220
        jdss-api-tools.exe get_product_version --node 192.168.0.220 --json

86. <b>Get serial number</b>.

    Show the JovianDSS serial number on one node. Use --json to return an object.

        jdss-api-tools.exe get_serial_number --node 192.168.0.220
        jdss-api-tools.exe get_serial_number --node 192.168.0.220 --json

87. <b>Get license status</b>.

    Show the JovianDSS activation status, license type and days until activation expires.
    Use --json to return an object.

        jdss-api-tools.exe get_license_status --node 192.168.0.220
        jdss-api-tools.exe get_license_status --node 192.168.0.220 --json

88. <b>List support plans</b>.

    List JovianDSS support plans on one node with their providers and validity periods in UTC.
    Use --json to return an array.

        jdss-api-tools.exe list_support_plans --node 192.168.0.220
        jdss-api-tools.exe list_support_plans --node 192.168.0.220 --json

89. <b>List license extensions</b>.

    List applied JovianDSS license extensions with their types and values.
    Use --json to return an array.

        jdss-api-tools.exe list_license_extensions --node 192.168.0.220
        jdss-api-tools.exe list_license_extensions --node 192.168.0.220 --json

90. <b>Get license agreement status</b>.

    Show whether the JovianDSS license agreement has been accepted on one node.
    Use --json to return an object.

        jdss-api-tools.exe get_license_agreement --node 192.168.0.220
        jdss-api-tools.exe get_license_agreement --node 192.168.0.220 --json

91. <b>List cluster nodes</b>.

    List nodes reported by the specified node, with their addresses, status and reachability.
    Use --json to return an array.

        jdss-api-tools.exe list_cluster_nodes --node 192.168.0.220
        jdss-api-tools.exe list_cluster_nodes --node 192.168.0.220 --json

92. <b>List cluster resources</b>.

    List cluster pools with their IDs, node IDs, status and management state.
    Use --json to return an array.

        jdss-api-tools.exe list_cluster_resources --node 192.168.0.220
        jdss-api-tools.exe list_cluster_resources --node 192.168.0.220 --json

93. <b>Get cluster status</b>.

    Show the cluster status and whether the cluster is enabled.
    Use --json to return an object.

        jdss-api-tools.exe get_cluster_status --node 192.168.0.220
        jdss-api-tools.exe get_cluster_status --node 192.168.0.220 --json

94. <b>List cluster rings</b>.

    List cluster rings with their IDs, status and interfaces assigned to each node.
    Use --json to return an array.

        jdss-api-tools.exe list_cluster_rings --node 192.168.0.220
        jdss-api-tools.exe list_cluster_rings --node 192.168.0.220 --json

95. <b>List cluster ping nodes</b>.

    List addresses monitored by the cluster and their status on each node.
    Use --json to return an array.

        jdss-api-tools.exe list_cluster_ping_nodes --node 192.168.0.220
        jdss-api-tools.exe list_cluster_ping_nodes --node 192.168.0.220 --json

96. <b>List cluster remote disk paths</b>.

    List remote disk paths with the interface and status on each cluster node.
    Use --json to return an array.

        jdss-api-tools.exe list_cluster_remote_disk_paths --node 192.168.0.220
        jdss-api-tools.exe list_cluster_remote_disk_paths --node 192.168.0.220 --json

97. <b>List cluster remote disks</b>.

    List remote cluster disks reported with iSCSI origin in the node disk inventory.
    Use --json to return an array.

        jdss-api-tools.exe list_cluster_remote_disks --node 192.168.0.220
        jdss-api-tools.exe list_cluster_remote_disks --node 192.168.0.220 --json

98. <b>List cluster local disks</b>.

    List disks reported with local origin in the specified node disk inventory.
    Use --json to return an array.

        jdss-api-tools.exe list_cluster_local_disks --node 192.168.0.220
        jdss-api-tools.exe list_cluster_local_disks --node 192.168.0.220 --json

99. <b>List cluster shared disks</b>.

    List disks reported as local and present on the specified node and at least one cluster peer.
    Match disks by ID. Use --json to return an array.

        jdss-api-tools.exe list_cluster_shared_disks --node 192.168.0.220
        jdss-api-tools.exe list_cluster_shared_disks --node 192.168.0.220 --json

100. <b>Get cluster ping node policy</b>.

    Show the configured cluster ping node policy. Use --json to return an object.

        jdss-api-tools.exe get_cluster_ping_nodes_policy --node 192.168.0.220
        jdss-api-tools.exe get_cluster_ping_nodes_policy --node 192.168.0.220 --json

101. <b>Get cluster node details</b>.

    Show details for a node ID reported by list_cluster_nodes. Use --json to return an object.

        jdss-api-tools.exe get_cluster_node --node 192.168.0.220 --node_id 51af01a0
        jdss-api-tools.exe get_cluster_node --node 192.168.0.220 --node_id 51af01a0 --json

102. <b>List cluster node interfaces</b>.

    List network interfaces for a node ID reported by list_cluster_nodes.
    Use --json to return an array.

        jdss-api-tools.exe list_cluster_node_interfaces --node 192.168.0.220 --node_id 51af01a0
        jdss-api-tools.exe list_cluster_node_interfaces --node 192.168.0.220 --node_id 51af01a0 --json

103. <b>List cluster node pools</b>.

    List pools for a node ID reported by list_cluster_nodes, with health and capacities.
    Use --json to return an array with capacities in bytes.

        jdss-api-tools.exe list_cluster_node_pools --node 192.168.0.220 --node_id 51af01a0
        jdss-api-tools.exe list_cluster_node_pools --node 192.168.0.220 --node_id 51af01a0 --json

104. <b>Get cluster node pool details</b>.

    Show a pool ID, health and capacities for the specified cluster node and pool.
    Use --json to return an object with capacities in bytes.

        jdss-api-tools.exe get_cluster_node_pool --node 192.168.0.220 --node_id 51af01a0 --pool Pool-0
        jdss-api-tools.exe get_cluster_node_pool --node 192.168.0.220 --node_id 51af01a0 --pool Pool-0 --json

105. <b>List cluster node Fibre Channel targets</b>.

    List Fibre Channel targets for a node ID reported by list_cluster_nodes.
    Use --json to return an array.

        jdss-api-tools.exe list_cluster_node_fc_targets --node 192.168.0.220 --node_id 51af01a0
        jdss-api-tools.exe list_cluster_node_fc_targets --node 192.168.0.220 --node_id 51af01a0 --json

106. <b>Get cluster node Fibre Channel target</b>.

    Show details for the specified cluster node ID and Fibre Channel target WWN.
    Use --json to return an object.

        jdss-api-tools.exe get_cluster_node_fc_target --node 192.168.0.220 --node_id 51af01a0 --wwn 21:00:00:00:00:00:00:01
        jdss-api-tools.exe get_cluster_node_fc_target --node 192.168.0.220 --node_id 51af01a0 --wwn 21:00:00:00:00:00:00:01 --json

107. <b>Get cluster node interface details</b>.

    Show details for the specified network interface on a cluster node.
    Use --json to return an object.

        jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.220 --node_id 51af01a0 --interface eth0
        jdss-api-tools.exe get_cluster_node_interface --node 192.168.0.220 --node_id 51af01a0 --interface eth0 --json

108. <b>Get cluster node status</b>.

    Show the cluster status and whether clustering is enabled for the selected node ID.
    Use --json to return an object.

        jdss-api-tools.exe get_cluster_node_status --node 192.168.0.220 --node_id 51af01a0
        jdss-api-tools.exe get_cluster_node_status --node 192.168.0.220 --node_id 51af01a0 --json

109. <b>Get cluster ping node details</b>.

    Show the status of a monitored address on each cluster node.
    Use --json to return an object.

        jdss-api-tools.exe get_cluster_ping_node --node 192.168.0.220 --address 192.0.2.10
        jdss-api-tools.exe get_cluster_ping_node --node 192.168.0.220 --address 192.0.2.10 --json

110. <b>Get cluster remote disk path</b>.

    Show the interfaces and status for a cluster remote disk path by ID.
    Use --json to return an object.

        jdss-api-tools.exe get_cluster_remote_disk_path --node 192.168.0.220 --path_id 0
        jdss-api-tools.exe get_cluster_remote_disk_path --node 192.168.0.220 --path_id 0 --json

111. <b>Get cluster ring details</b>.

    Show the status and node interfaces for a cluster ring by ID.
    Use --json to return an object.

        jdss-api-tools.exe get_cluster_ring --node 192.168.0.220 --ring_id 0
        jdss-api-tools.exe get_cluster_ring --node 192.168.0.220 --ring_id 0 --json

112. <b>Get cluster resource details</b>.

    Show the cluster resource for the specified pool, including its node, status and management state.
    Use --json to return an object.

        jdss-api-tools.exe get_cluster_resource --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_cluster_resource --node 192.168.0.220 --pool Pool-0 --json

113. <b>Get pool details</b>.

    Show the pool ID, health and capacities for a pool on the specified node.
    Use --json to return an object with capacities in bytes.

        jdss-api-tools.exe get_pool --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool --node 192.168.0.220 --pool Pool-0 --json

114. <b>List pool disks</b>.

    List disks belonging to the specified pool on one node. Use --json to return an array.

        jdss-api-tools.exe list_pool_disks --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe list_pool_disks --node 192.168.0.220 --pool Pool-0 --json

115. <b>Get pool disk details</b>.

    Show details for a disk ID reported by list_pool_disks. Use --json to return an object.

        jdss-api-tools.exe get_pool_disk --node 192.168.0.220 --pool Pool-0 --disk_id wwn-0x5000039fdadcc2f6
        jdss-api-tools.exe get_pool_disk --node 192.168.0.220 --pool Pool-0 --disk_id wwn-0x5000039fdadcc2f6 --json

116. <b>List pool vdevs</b>.

    List vdevs for the specified pool with their type, health and disk count.
    Use --json to return an array with disk details.

        jdss-api-tools.exe list_pool_vdevs --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe list_pool_vdevs --node 192.168.0.220 --pool Pool-0 --json

117. <b>Get pool vdev details</b>.

    Show details for a vdev name reported by list_pool_vdevs. Use --json to return an object.

        jdss-api-tools.exe get_pool_vdev --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0
        jdss-api-tools.exe get_pool_vdev --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0 --json

118. <b>List pool vdev disks</b>.

    List disks for a vdev name reported by list_pool_vdevs. Use --json to return an array.

        jdss-api-tools.exe list_pool_vdev_disks --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0
        jdss-api-tools.exe list_pool_vdev_disks --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0 --json

119. <b>Get pool vdev disk details</b>.

    Show details for a disk ID reported by list_pool_vdev_disks. Use --json to return an object.

        jdss-api-tools.exe get_pool_vdev_disk --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0 --disk_id wwn-0x5000039fdadcc2f6
        jdss-api-tools.exe get_pool_vdev_disk --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0 --disk_id wwn-0x5000039fdadcc2f6 --json

120. <b>Get pool scrub status</b>.

    Show the current or last pool scan, including its type, state, progress and errors.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_scrub_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_scrub_status --node 192.168.0.220 --pool Pool-0 --json

121. <b>Get pool scrub schedule</b>.

    List scheduled scrubs for the specified pool. Use --json to return an array.

        jdss-api-tools.exe get_pool_scrub_schedule --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_scrub_schedule --node 192.168.0.220 --pool Pool-0 --json

122. <b>Get pool TRIM status</b>.

    Show the pool autotrim setting and reported TRIM status and progress for its vdev disks.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_trim_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_trim_status --node 192.168.0.220 --pool Pool-0 --json

123. <b>Get pool disk initialization status</b>.

    Show the reported initialization status and progress for the disks of a pool.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_initialize_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_initialize_status --node 192.168.0.220 --pool Pool-0 --json

124. <b>Get pool resilver status</b>.

    Show the pool scan status when the node reports a resilver.
    With --json, scan is null if the node reports no resilver.

        jdss-api-tools.exe get_pool_resilver_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_resilver_status --node 192.168.0.220 --pool Pool-0 --json

125. <b>Get pool I/O statistics</b>.

    Show the pool I/O counters reported by JovianDSS. Use --json to return an object.

        jdss-api-tools.exe get_pool_iostats --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_iostats --node 192.168.0.220 --pool Pool-0 --json

126. <b>Get pool encryption status</b>.

    Show whether pool encryption is enabled and whether its password is configured.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_encryption_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_encryption_status --node 192.168.0.220 --pool Pool-0 --json

127. <b>Get pool deduplication status</b>.

    Show the pool deduplication setting and ratio reported by JovianDSS.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_dedup_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_dedup_status --node 192.168.0.220 --pool Pool-0 --json

128. <b>Get pool autoreplace status</b>.

    Show whether automatic disk replacement is enabled for the pool.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_autoreplace_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_autoreplace_status --node 192.168.0.220 --pool Pool-0 --json

129. <b>Get pool import status</b>.

    Show the pool import result and individual import steps.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_import_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_import_status --node 192.168.0.220 --pool Pool-0 --json

130. <b>Get pool special small blocks</b>.

    Show the special_small_blocks setting for the specified pool.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_special_small_blocks --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_special_small_blocks --node 192.168.0.220 --pool Pool-0 --json

131. <b>Get pool system volume upgrade status</b>.

    Show the system volume upgrade status for the specified pool.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_sysvol_upgrade_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_sysvol_upgrade_status --node 192.168.0.220 --pool Pool-0 --json

132. <b>Get pool licensed storage capacity</b>.

    Show the licensed storage capacity reported for the specified pool in bytes.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_license_storage_capacity --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_license_storage_capacity --node 192.168.0.220 --pool Pool-0 --json

133. <b>Get current pool operation</b>.

    Show the current operation reported for the specified pool.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_operation --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_operation --node 192.168.0.220 --pool Pool-0 --json

134. <b>Get pool status</b>.

    Show the pool health and status code reported by JovianDSS.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_status --node 192.168.0.220 --pool Pool-0 --json

135. <b>Get pool health</b>.

    Show the health of the specified pool. Use --json to return an object.

        jdss-api-tools.exe get_pool_health --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_health --node 192.168.0.220 --pool Pool-0 --json

136. <b>Get pool size</b>.

    Show the total capacity of the specified pool in bytes. Use --json to return an object.

        jdss-api-tools.exe get_pool_size --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_size --node 192.168.0.220 --pool Pool-0 --json

137. <b>Get available pool capacity</b>.

    Show the available capacity of the specified pool in bytes. Use --json to return an object.

        jdss-api-tools.exe get_pool_available --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_available --node 192.168.0.220 --pool Pool-0 --json

138. <b>Get used pool capacity</b>.

    Show total capacity minus available capacity in bytes for the specified pool.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_used --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_used --node 192.168.0.220 --pool Pool-0 --json

139. <b>Get pool usage percentage</b>.

    Show used capacity as a percentage of total pool capacity, rounded to two decimal places.
    With --json, usage_percent is null if the percentage cannot be calculated.

        jdss-api-tools.exe get_pool_usage_percent --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_usage_percent --node 192.168.0.220 --pool Pool-0 --json

140. <b>Get available pool capacity percentage</b>.

    Show available capacity as a percentage of total pool capacity, rounded to two decimal places.
    With --json, available_percent is null if the percentage cannot be calculated.

        jdss-api-tools.exe get_pool_available_percent --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_available_percent --node 192.168.0.220 --pool Pool-0 --json

141. <b>Get pool capacity</b>.

    Show total, used and available pool capacity in bytes, plus used and available percentages.
    Calculate used capacity as total minus available capacity and round percentages to two decimal places.
    Use --json to return an object.

        jdss-api-tools.exe get_pool_capacity --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_capacity --node 192.168.0.220 --pool Pool-0 --json

        jdss-api-tools.exe get_pool_fragmentation --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_fragmentation --node 192.168.0.220 --pool Pool-0 --json

If the node does not report pool fragmentation, the table shows Unavailable and JSON returns null for fragmentation_percent.

        jdss-api-tools.exe get_pool_expand_size --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_expand_size --node 192.168.0.220 --pool Pool-0 --json

If the node does not report expandable capacity, the table shows Unavailable and JSON returns null for expand_size_bytes.

        jdss-api-tools.exe get_pool_autoexpand_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_autoexpand_status --node 192.168.0.220 --pool Pool-0 --json

If the node does not report autoexpand, the table shows Unavailable and JSON returns null for enabled.

        jdss-api-tools.exe get_pool_failmode --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_failmode --node 192.168.0.220 --pool Pool-0 --json

If the node does not report failmode, the table shows Unavailable and JSON returns null for failmode.

        jdss-api-tools.exe get_pool_readonly_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_readonly_status --node 192.168.0.220 --pool Pool-0 --json

If the node does not report read-only status, the table shows Unavailable and JSON returns null for readonly.

        jdss-api-tools.exe get_pool_multihost_status --node 192.168.0.220 --pool Pool-0
        jdss-api-tools.exe get_pool_multihost_status --node 192.168.0.220 --pool Pool-0 --json

If the node does not report multihost status, the table shows Unavailable and JSON returns null for multihost.

 After any modifications of source of jdss-api-tools.py,
 run pyinstaller to create new jdss-api-tools.exe:

        pyinstaller.exe --onefile jdss-api-tools.py

 And try it:

    C:\Python\Scripts\dist>jdss-api-tools.exe -h

 NOTE:
 To fix anti-virus false positive problem of the exe file generated using PyInstaller,
 it needs to re-compile the pyinstaller bootloader. Follow step-by-step below:

        1) git clone https://github.com/pyinstaller/pyinstaller         # download the source
        2) cd pyinstaller
        3) cd bootloader
        4) python ./waf distclean all               # to build the bootloader for your system
        5) cd ..                            
        5) python setup.py install             # to install the fresh re-compiled pyinstaller  
        6) pyinstaller.exe --onefile jdss-api-tools.py             # to create the executable

 Missing Python modules need to be installed with pip, e.g.:

    C:\Python\Scripts>pip install ipcalc
    C:\Python\Scripts>pip install ping3
    C:\Python\Scripts>pip install colorama
    C:\Python\Scripts>pip install requests
    ...

 NOTE:
 Some modules may requrie MS Visual Studio:
 https://visualstudio.microsoft.com/downloads
 In case of error: "msvcr100.dll missing...",
 download and install "Microsoft Visual C++ 2010 Redistributable Package (x86)": vcredist_x86.exe
#######################################################################################

<b>Get help:</b>

         jdss-api-tools.exe -h

<b>Get help for a single command:</b>

         jdss-api-tools.exe create_factory_setup_files
         jdss-api-tools.exe batch_setup
         jdss-api-tools.exe create_pool
      ...

<b>Commands:</b>

 <pre>clone                         	clone_existing_snapshot       	create_pool
destroy_test_pool             	scrub                         	set_scrub_scheduler
create_storage_resource       	modify_volume                 	attach_volume_to_iscsi_target
detach_volume_from_iscsi_target	detach_disk_from_pool         	remove_disk_from_pool
add_read_cache_disk           	delete_clone                  	delete_clones
delete_snapshots              	delete_clone_existing_snapshot	set_host
set_time                      	network                       	create_bond
delete_bond                   	bind_cluster                  	disconnect_cluster
add_ring                      	set_ping_nodes                	set_mirror_path
create_vip                    	start_cluster                 	stop_cluster
move                          	info                          	download_settings
list_snapshots                	shutdown                      	reboot
batch_setup                   	create_factory_setup_files    	activate
import                        	export                        	cli
initialize                    	get_destination_flag          	set_destination_flag
list_odp_tasks                	get_odp_task                  	set_odp_task_state
restart_odp_tasks             	create_volume                 	disk_health
list_disks                    	download_logs                 	list_iscsi_sessions
create_odp_task               	modify_odp_task               	create_snapshot
rollback_snapshot             	delete_volume                 	restore_settings
generate_readme               	delete_snapshot               	delete_odp_task
</pre>
list_volumes                  	list_pools                    	list_shares
list_iscsi_targets            	list_iscsi_luns               	list_fc_targets
list_fc_luns                  	list_fc_groups                	list_fc_initiators
list_iscsi_initiators         	list_iscsi_portals            	list_vips
list_network_interfaces       	list_network_routes           	list_dns_servers
get_default_gateway           	list_ntp_servers              	get_timezone
get_system_time               	get_ntp_status                	get_hostname
get_server_name               	get_server_description        	get_product_version
get_serial_number             	get_license_status            	list_support_plans
list_license_extensions       	get_license_agreement         	list_cluster_nodes
list_cluster_resources        	get_cluster_status            	list_cluster_rings
list_cluster_ping_nodes       	list_cluster_remote_disk_paths	list_cluster_remote_disks
list_cluster_local_disks      	list_cluster_shared_disks     	get_cluster_ping_nodes_policy
get_cluster_node              	list_cluster_node_interfaces  	list_cluster_node_pools
get_cluster_node_pool         	list_cluster_node_fc_targets  	get_cluster_node_fc_target
get_cluster_node_interface    	get_cluster_node_status       	get_cluster_ping_node
get_cluster_remote_disk_path  	get_cluster_ring              	get_cluster_resource
get_pool                      	list_pool_disks               	get_pool_disk
list_pool_vdevs               	get_pool_vdev                 	list_pool_vdev_disks
get_pool_vdev_disk            	get_pool_scrub_status         	get_pool_scrub_schedule
get_pool_trim_status          	get_pool_initialize_status    	get_pool_resilver_status
get_pool_iostats              	get_pool_encryption_status    	get_pool_dedup_status
get_pool_autoreplace_status   	get_pool_import_status        	get_pool_special_small_blocks
get_pool_sysvol_upgrade_status	get_pool_license_storage_capacity	get_pool_operation
get_pool_status               	get_pool_health               	get_pool_size
get_pool_available            	get_pool_used                 	get_pool_usage_percent
get_pool_available_percent    	get_pool_capacity
get_pool_fragmentation        	get_pool_expand_size           	get_pool_autoexpand_status
get_pool_failmode             	get_pool_readonly_status      	get_pool_multihost_status
