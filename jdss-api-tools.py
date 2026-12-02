"""
After any modifications of source of jdss-api-tools.py,
run pyinstaller to create new jdss-api-tools.exe:

pyinstaller.exe --onefile jdss-api-tools.py

And try it:
C:\Python\Scripts\dist>jdss-api-tools.exe -h

NOTE:
To fix anti-virus false positive problem of the exe file generated using PyInstaller,
it needs to re-compile the pyinstaller bootloader. Follow step-by-step below:

1) git clone https://github.com/pyinstaller/pyinstaller             # download the source
2) cd pyinstaller
3) cd bootloader
4) python ./waf distclean all                                       # to build the bootloader for your system
5) cd ..                            
6) python setup.py install                                          # to install the fresh re-compiled pyinstaller
7) pyinstaller.exe --onefile jdss-api-tools.py                      # to create the executable

Missing Python modules need to be installed with pip, e.g.:

C:\Python\Scripts>pip install ipcalc
C:\Python\Scripts>pip install ping3
C:\Python\Scripts>pip install colorama
C:\Python\Scripts>pip install requests

NOTE:
Some modules may require MS Visual Studio:
https://visualstudio.microsoft.com/downloads

In case of error: "msvcr100.dll missing...",
download and install "Microsoft Visual C++ 2010 Redistributable Package (x86)": vcredist_x86.exe


2018-02-07  initial release
2018-03-06  add create_pool
2018-03-18  add delete_clone (it deletes the snapshot as well) (kris@dddistribution.be)
2018-04-23  add set_host --host --server --description
2018-04-23  add network
2018-04-23  add info
2018-05-05  add network info
2018-05-06  add pools info
2018-05-28  add set_time
2018-06-06  fix spelling
2018-06-07  add clone_existing_snapshot (kris@dddistribution.be)
2018-06-09  add delete_clone_existing_snapshot (kris@dddistribution.be)
2018-06-21  add user defined share name for clone and make share invisible by default
2018-06-23  add bond create and delete
2018-06-25  add bind_cluster
2018-07-03  add HA-cluster mirror path
2018-07-03  add start-cluster
2018-07-05  add move (failover)
2018-07-24  add missing msg for ip addr change
2018-07-27  network improvements and fixes
2018-08-08  add create_vip
2018-08-27  add create storage resources and scrub and help-in-color
2018-09-05  add batch_setup, create_factory_setup_files, scrub, set_scrub_scheduler, node-ip requires --nodes prefix
2018-09-08  add volumes details in info
2018-10-10  info lists snapshot
2018-10-12  info show snapshot age
2018-10-19  add modify_volume
2018-11-02  add quota & reservation
2018-11-22  online help improve
2018-11-25  add disk_size_range
2018-11-27  new_dns & ntp_servers are list now
2018-11-30  add --zvols_per_target option
2018-12-02  add increment option
2018-12-31  add number_of_disks_in_jbod for raidz2 & raidz3
2019-01-13  add new_gw, new_dns for batch setup
2019-03-15  add online activation
2019-03-22  add pool import
2019-05-18  improve info output (show if listed volume is nas or san volume)
2019-05-18  add list_snapshots (kris@dddistribution.be)
2019-05-22  fix problem auto target name while host name using upper case
2019-05-22  set iSCSI mode=BIO (as in up27 defaults to FIO) while iSCSI target attach
2019-05-22  do not exit after error on target or volume creation
2019-06-01  add detach_volume_from_iscsi_target
2019-06-13  add sync option to create_storage_resource
2019-06-18  add blocksize and recordsize for create_storage_resource
2019-07-02  add detach_disk_from_pool
2019-07-07  add delay to Move function
2019-07-29  add attach_volume_to_iscsi_target (kris@dddistribution.be)
2019-08-22  add delete clones
2019-09-09  add delete snapshots
2020-01-10  validation removed: as from up28 it is NOT required to keep ping in the same subnet as ring
2020-01-17  add primarycache and secondarycache option for create_clone
2020-01-23  add primarycache and secondarycache option for create_storage_resource
2020-03-05  fixed get_all_volume_snapshots_older_than_given_age for datasets
2020-03-05  add ".iscsi" segment into iscsi target template & add Europe/Amsterdam timezone
2020-03-16  add forced reboot be used as hard-reset equivalent (requires up29 or newer)
2020-03-27  add cluster second ring
2020-04-09  add volume size modify
2020-05-20  add ".iscsi" segment into auto generated iscsi target
2021-04-07  add export pool command
2021-05-31  move to python ver.3.9.5
2021-06-09  replace imported module jovianapi with local function call_requests
2021-09-06  fixed KeyError while delete snapshots
2022-01-13  fixed create & delete clone, help text for scrub_action
2022-02-03  improve pylint score
2022-02-06  improve pylint score
2022-02-09  fix forced reboot & shutdown
2022-02-18  fix move function
2022-05-03  add stop cluster
2022-07-22  add remove_disk_from_pool
2022-07-22  add add_read_cache_disk
2022-07-28  add list_snapshots options: all_dataset_snapshots, all_zvol_snapshots
2022-08-22  add download settings, change volblocksize default to 16KB
2022-09-08  add disconnect_cluster
2023-01-30  fix for variable referenced before assignment
2023-08-22  fix is_node_running_any_unmanaged_pool
2023-09-08  add wait_for_all_cluster_resources_started in reboot and move function
2023-09-20  fix zip_n function
2023-09-20  add destroy_test_pool
2023-12-28  add enable/disable cli
2024-03-12  add pool initialize: start, cancel, suspend
2025-05-29  add visible=True for SMB in create_share func
"""

import os, sys, re, time, string, datetime, argparse, json, ssl, tempfile, ping3, requests, urllib3
from colorama import init, Fore, Style
from contextlib import redirect_stdout
from urllib.parse import quote
from uuid import uuid4

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


__author__  = 'janusz.bak@open-e.com'
__version__ = 1.2

## Script global variables
#api_version             = '/api/v3'  will be defined in call_requests
api_timeout             = 300
action                  = ''
action_message          = ''
json_output             = False
JSON_READ_COMMANDS = (
    'get_destination_flag', 'list_odp_tasks', 'get_odp_task', 'list_disks', 'list_volumes', 'list_pools', 'list_shares',
    'disk_health', 'list_iscsi_targets', 'list_iscsi_luns', 'list_fc_targets', 'list_fc_luns', 'list_fc_groups', 'list_fc_initiators', 'list_iscsi_initiators', 'list_iscsi_portals', 'list_vips', 'list_network_interfaces', 'list_network_routes', 'list_dns_servers', 'get_default_gateway', 'list_ntp_servers', 'get_timezone', 'get_system_time', 'get_ntp_status', 'get_hostname', 'get_server_name', 'get_server_description', 'get_product_version', 'get_serial_number', 'get_license_status', 'list_support_plans', 'list_license_extensions', 'get_license_agreement', 'list_cluster_nodes', 'list_cluster_resources', 'get_cluster_status', 'list_cluster_rings', 'list_cluster_ping_nodes', 'list_cluster_remote_disk_paths', 'list_cluster_remote_disks', 'list_cluster_local_disks', 'list_cluster_shared_disks', 'get_cluster_ping_nodes_policy', 'get_cluster_node', 'list_cluster_node_interfaces', 'list_cluster_node_pools', 'get_cluster_node_pool', 'list_cluster_node_fc_targets', 'get_cluster_node_fc_target', 'get_cluster_node_interface', 'get_cluster_node_status', 'get_cluster_ping_node', 'get_cluster_remote_disk_path', 'get_cluster_ring', 'get_cluster_resource', 'get_pool', 'list_pool_disks', 'get_pool_disk', 'list_pool_vdevs', 'get_pool_vdev', 'list_pool_vdev_disks', 'get_pool_vdev_disk', 'get_pool_scrub_status', 'get_pool_scrub_schedule', 'get_pool_trim_status', 'get_pool_initialize_status', 'get_pool_resilver_status', 'get_pool_iostats', 'get_pool_encryption_status', 'get_pool_dedup_status', 'get_pool_autoreplace_status', 'get_pool_import_status', 'get_pool_special_small_blocks', 'get_pool_sysvol_upgrade_status', 'get_pool_license_storage_capacity', 'get_pool_operation', 'get_pool_status', 'get_pool_health', 'get_pool_size', 'get_pool_available', 'get_pool_used', 'get_pool_usage_percent', 'get_pool_available_percent', 'get_pool_capacity', 'get_pool_fragmentation', 'get_pool_expand_size', 'get_pool_autoexpand_status', 'get_pool_failmode', 'get_pool_readonly_status', 'get_pool_multihost_status', 'list_iscsi_sessions', 'rollback_snapshot', 'info', 'list_snapshots',
)
delay                   = 0
nodes                   = []
auto_target_name        = "iqn.auto.api.backup.target"        
auto_scsiid             = time.strftime("%Yi%mi%di%Hi%M")  #"1234567890123456"
auto_snap_name          = "auto_api_backup_snap"
auto_vol_clone_name     = "_auto_api_vol_clone"
auto_zvol_clone_name    = "_auto_api_zvol_clone"
increment_options       = [1,5,10,15,20,50,100,150,200,500,1000]
time_periods            = 'year month week day hour minute second'.split()
line_separator          = '='*62
BOLD     = Style.BRIGHT         ## '\x1b[1m'
END      = Style.NORMAL         ## '\x1b[22m'
LG       = Fore.LIGHTGREEN_EX   ## '\x1b[92m'
ENDF     = Fore.RESET           ## '\x1b[39m'

KiB,MiB,GiB,TiB = (pow(1024,i) for i in (1,2,3,4))

## TARGET NAME sys, re, time, string, datetime, argparse, ping3, requests, json, urllib3
target_name_prefix= "iqn.%s-%s.iscsi:jdss.target" % (time.strftime("%Y"),time.strftime("%m"))

## ZVOL NAME
zvol_name_prefix = 'zvol00'


def get(endpoint, *, api_version='auto'):
    return call_requests('GET', endpoint, api_version=api_version)


def put(endpoint, data={}, *, api_version='auto'):
    return call_requests('PUT', endpoint, data, api_version=api_version)


def post(endpoint, data={}, *, stream=False, files=None, api_version='auto'):
    return call_requests('POST', endpoint, data, stream=stream, files=files, api_version=api_version)


def delete(endpoint, data={}, *, api_version='auto'):
    return call_requests('DELETE', endpoint, data, api_version=api_version)


def select_api_version(target_node, requested_version):
    version = 'v4' if requested_version == 'auto' else requested_version
    result = request_api('GET', '/conn_test', version, target_node, timeout=(3, 5))
    if api_http_status == 200 and result == 'OK':
        return version
    if requested_version == 'auto' and api_http_status in (404, 405, 501):
        result = request_api('GET', '/conn_test', 'v3', target_node, timeout=(3, 5))
        if api_http_status == 200 and result == 'OK':
            return 'v3'
    return None


def api_connection_test_passed(target_node=None):
    return select_api_version(target_node or node, preferred_api_version) is not None


def call_requests(method, endpoint, data=None, *, stream=False, files=None, api_version='auto'):
    if api_version != 'auto' and preferred_api_version not in ('auto', api_version):
        sys_exit_with_timestamp(f'Error: {endpoint} requires REST API {api_version}')
    requested_version = preferred_api_version if api_version == 'auto' else api_version
    version = wait_for_node(requested_version)
    result = request_api(method, endpoint, version, node, data, stream=stream, files=files)

    route_missing = api_http_status == 404 and isinstance(error, str) and error.startswith(
        'The requested URL was not found on the server'
    )
    if method == 'GET' and requested_version == 'auto' and version == 'v4' and (
        route_missing or api_http_status in (405, 501)
    ):
        result = request_api(method, endpoint, 'v3', node, data, stream=stream, files=files)
    return result


def request_api(method, endpoint, version, request_node, data=None, *, stream=False, files=None, timeout=None):
    global error, timeouted, api_http_status
    response = error = error_message = None
    api_http_status = 0
    timeouted = False
    timeout = api_timeout if timeout is None else timeout
    volume_inventory = (
        method == 'GET' and version == 'v4'
        and re.fullmatch(r'/pools/[^/]+/(?:nas-volumes|volumes)', endpoint)
    )
    if volume_inventory:
        # v4 wraps the volume inventory in a paginated response, unlike v3.
        endpoint += '?page=0&per_page=0'
    try:
        r = dict(GET    = requests.get,
                 PUT    = requests.put,
                 POST   = requests.post,
                 DELETE = requests.delete)[method](url=f"https://{request_node}:{api_port}/api/{version}/{endpoint.lstrip('/')}",
                                                   json=data if files is None else None, files=files,
                                                   auth=(api_user, api_password), timeout=timeout, verify=ca_cert or False,
                                                   stream=stream)

        http_code = api_http_status = r.status_code
        if stream and http_code == 200:
            error = ''
            return r
        if stream and http_code in (201, 204):
            r.close()
            error = f'unexpected HTTP status {http_code}'
            return ''
        if endpoint.strip('/').startswith('settings') and endpoint.endswith('.cnf'): # binary output for download settings
            response = r.content
        else:
            response = r.json()['data']        # json output
            if volume_inventory and isinstance(response, dict) and isinstance(response.get('entries'), list):
                response = response['entries']
        if http_code not in (200, 201, 204):
            error_message = str(r.json()['error']['message'])
    except Exception as err: #Exception example :"HTTPSConnectionPool(host='192.168.0.82', port=82): Max retries exceeded with url: /api/v3/conn_test (Caused by ConnectTimeoutError(<urllib3.connection.HTTPSConnection object at 0x000002D67E009280>, 'Connection to 192.168.0.82 timed out. (connect timeout=15)'))"
        if ca_cert and isinstance(err, requests.exceptions.SSLError):
            sys_exit_with_timestamp(f'Error: TLS verification failed for {request_node}:{api_port}: {err}')
        if endpoint in ('/power/reboot','/power/shutdown') and force:
            return '' ## after the force down the node is GONE
        timeouted = 'ConnectTimeoutError' in str(err)
    error = '' if api_http_status in (200, 201, 204) else error_message or api_http_status
    return '' if response is None else response


def wait_for_node(requested_version=None):
    if requested_version is None:
        requested_version = preferred_api_version
    waiting_dots_printed = False

    counter = 0; repeat = 1000
    while True:
        version = select_api_version(node, requested_version)
        if version is None:
            if api_http_status in (401, 403, 404, 405, 501):
                sys_exit_with_timestamp(f'Error: REST API readiness check failed on {node}:{api_port} (HTTP {api_http_status}): {error}')
            if counter in (2,3):
                print_with_timestamp(f"The REST API on {node}:{api_port} is not ready over HTTPS")
            elif counter == 4:
                print_with_timestamp(f"Please enable REST API on {node} in GUI: System Settings \
                                     -> Administration -> REST access, or check access credentials")
            elif counter > 4:
                print('.',end='')
                waiting_dots_printed = True
        else:
            if to_print_timestamp_msg.get(node):
                if waiting_dots_printed: print()
                if action_message:
                    print_with_timestamp(action_message)
                else:
                    print_with_timestamp(f"Node {node} is running")
                to_print_timestamp_msg[node] = False
            return version
        counter += 1
        time.sleep(3)
        if counter == repeat:   ## Connection timed out
            sys_exit_with_timestamp(f"Connection timed out: {node}")


def get_args(batch_args_line=None):
    r'''
{LG}jdss-api-tools{ENDF}


{BOLD}Execute single or batch commands for automated setup or to control JovianDSS remotely.{END}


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


{BOLD}Commands:{END}

{LG}{COMMANDS}{ENDF}

{BOLD}Commands description:{END}

{} {BOLD}Create clone{END} of iSCSI volume zvol00 from Pool-0 and attach to iSCSI target.

    Every time it runs, it will delete the clone created last run and re-create new one.
    So, the target exports most recent data every run.
    The example is using default password and port.
    Tools automatically recognize the volume type. If given volume is iSCSI volume,
    the clone of the iSCSI volume will be attached to iSCSI target.
    If given volume is NAS dataset, the created clone will be exported via network share.
    The example is using default password and port.

    {LG}%(prog)s clone --pool Pool-0 --volume zvol00 --node 192.168.0.220{ENDF}

    By default primarycache and secondarycache is set to all. It can be disabled or set to cache metadata only:

    {LG}%(prog)s clone --pool Pool-0 --volume zvol00 --primarycache none --secondarycache none --node 192.168.0.220{ENDF}
    {LG}%(prog)s clone --pool Pool-0 --volume zvol00 --primarycache metadata --secondarycache none --node 192.168.0.220{ENDF}


    {BOLD}Create clone{END} of NAS volume vol00 from Pool-0 and share via new created SMB share.

    Every time it runs, it will delete the clone created last run and re-create new one.
    So, the share exports most recent data every run. The share is invisible by default.
    The example is using default password and port and makes the share {BOLD}visible{END} with default share name
    and primarycache set to metadata only.

    {LG}%(prog)s clone --pool Pool-0 --volume vol00 --visible --primarycache metadata --node 192.168.0.220{ENDF}

    The following examples are using default password and port and make the shares {BOLD}invisible{END}.

    {LG}%(prog)s clone --pool Pool-0 --volume vol00 --share_name vol00_backup --node 192.168.0.220{ENDF}
    {LG}%(prog)s clone --pool Pool-0 --volume vol01 --share_name vol01_backup --node 192.168.0.220{ENDF}


    {BOLD}Create clone{END} of existing snapshot on iSCSI volume zvol00 from Pool-0 and attach to iSCSI target.

    The example is using password 12345 and default port.

    {LG}%(prog)s clone_existing_snapshot --pool Pool-0 --volume zvol00 --snapshot autosnap_2018-06-07-080000 --node 192.168.0.220 --pswd 12345{ENDF}


    {BOLD}Create clone{END} of existing snapshot on NAS volume vol00 from Pool-0 and share via new created SMB share.

    The example is using password 12345 and default port.

    {LG}%(prog)s clone_existing_snapshot --pool Pool-0 --volume vol00 --snapshot autosnap_2018-06-07-080000 --node 192.168.0.220 --pswd 12345{ENDF}



{} {BOLD}Delete clone{END} of iSCSI volume zvol00 from Pool-0.

    {LG}%(prog)s delete_clone --pool Pool-0 --volume zvol00 --node 192.168.0.220{ENDF}


    {BOLD}Delete clone{END} of NAS volume vol00 from Pool-0.

    {LG}%(prog)s delete_clone --pool Pool-0 --volume vol00 --node 192.168.0.220{ENDF}


    {BOLD}Delete clone{END} of existing snapshot on iSCSI volume zvol00 from Pool-0.

    The example is using password 12345 and default port.

    {LG}%(prog)s delete_clone_existing_snapshot --pool Pool-0 --volume zvol00 --snapshot autosnap_2018-06-07-080000 --node 192.168.0.220 --pswd 12345{ENDF}


    {BOLD}Delete clone{END} of existing snapshot on NAS volume vol00 from Pool-0.

    The example is using password 12345 and default port.

    {LG}%(prog)s delete_clone_existing_snapshot --pool Pool-0 --volume vol00 --snapshot autosnap_2018-06-07-080000 --node 192.168.0.220 --pswd 12345{ENDF}


{} {BOLD}Delete clones{END} (time-based).

    Delete clones of provided volume and pool with creation date older than provided time period.

    This example deletes clones of iSCSI zvol00 from Pool-0 with 5 seconds prompted delay, older than 2 months and 15 days.

    {LG}%(prog)s delete_clones --pool Pool-0 --volume zvol00 --older_than 2months 15days --delay 5 --node 192.168.0.220{ENDF}

    The older_than option is human readable clone age written with or without spaces with following units:
    year(s),y   month(s),m   week(s),w   day(s),d   hour(s),h   minute(s),min   second(s),sec,s
    Examples:  2m15d  -> two and a half months
               3w1d12h -> three weeks, one day and twelf hours
               2hours30min -> two and a half hours
               2hours 30min -> two and a half hours (with space between)

    {BOLD}Delete all (older_than 0 seconds) clones{END} of NAS volume vol00 from Pool-0.

    {LG}%(prog)s delete_clones --pool Pool-0 --volume vol00 --older_than 0seconds --delay 1 --node 192.168.0.220{ENDF}

    In order to delete all clones, the older_than must be zero.
    If the older_than option is missing, nothing will be deleted.


{} {BOLD}Delete snapshots{END} (time-based).

    Delete snapshots of provided volume and pool with creation date older than provided time period.

    This example deletes snapshots of iSCSI zvol00 from Pool-0 with 1 seconds prompted delay, older than 2 months and 15 days.

    {LG}%(prog)s delete_snapshots --pool Pool-0 --volume zvol00 --older_than 2months 15days --delay 1 --node 192.168.0.220{ENDF}

    The older_than option is human readable clone age written with or without spaces with following units:
    year(s),y   month(s),m   week(s),w   day(s),d   hour(s),h   minute(s),min   second(s),sec,s
    Examples:  2m15d  -> two and a half months
               3w1d12h -> three weeks, one day and twelf hours
               2hours30min -> two and a half hours
               2hours 30min -> two and a half hours (with space between)

    {BOLD}Delete all (older_than 0 seconds) snapshots{END} of NAS volume vol00 from Pool-0.

    {LG}%(prog)s delete_snapshots --pool Pool-0 --volume vol00 --older_than 0seconds --delay 1 --node 192.168.0.220{ENDF}

    In order to delete all snapshots, the older_than must be zero.
    If the older_than option is missing, nothing will be deleted.


{} {BOLD}Create pool{END} on single node or cluster with single JBOD:

    Pool-0 with 2 * raidz1 (3 disks) total 6 disks.

    Command create_pool creates data-groups only and use disks within provided disk_size_range,

    {LG}%(prog)s create_pool --pool Pool-0 --vdevs 2 --vdev raidz1 --vdev_disks 3 --disk_size_range 900GB 2TB --node 192.168.0.220{ENDF}

    if disk_size_range is omitted it takes disks with size near to avarage-disks-size. Default size difference is 5GB.

    {LG}%(prog)s create_pool --pool Pool-0 --vdevs 2 --vdev raidz1 --vdev_disks 3 --node 192.168.0.220{ENDF}

    The default size difference of 5GB can be changed with tolerance option.

    {LG}%(prog)s create_pool --pool Pool-0 --vdevs 2 --vdev raidz1 --vdev_disks 3 --tolerance 50GB --node 192.168.0.220{ENDF}


    {BOLD}Create pool{END} on Metro Cluster with single JBOD with 4-way mirrors:

    Pool-0 with 2 * mirrors (4 disks) total 8 disks.

    {LG}%(prog)s create_pool --pool Pool-0 --vdevs 2 --vdev mirror --vdev_disks 4 --node 192.168.0.220{ENDF}


    {BOLD}Create pool{END} with raidz2 (4 disks each) over 4 JBODs with 60 HDD each.

    Every raidz2 vdev consists of disks from all 4 JBODs. An interactive menu will be started.
    In order to read disks, POWER-ON single JBOD only. Read disks selecting "0" for the first JBOD.
    Next, POWER-OFF the first JBOD and POWER-ON the second one. Read disks of the second JBOD selecting "1".
    Repeat the procedure until all disks from all JBODs are read. Finally, create the pool selecting "args_count" from the menu.

    {LG}%(prog)s create_pool --pool Pool-0 --jbods 4 --vdevs 60 --vdev raidz2 --vdev_disks 4 --node 192.168.0.220{ENDF}


{} {BOLD}Destroy TEST pool{END}:

    The destroy_test_pool command deletes a test pool. The word "TEST" must be included in the pool name.

    {LG}%(prog)s destroy_test_pool --pool Pool-TEST --node 192.168.0.220{ENDF}


{} {BOLD}Import pool{END}:

    Get list of pools available for import:

    {LG}%(prog)s import --node 192.168.0.220{ENDF}

    Import pool Pool-0:

    {LG}%(prog)s import --pool Pool-0 --node 192.168.0.220{ENDF}

    Import pool Pool-0 with force option.
    Forces import, even if the pool appears to be potentially active.

    {LG}%(prog)s import --pool Pool-0 --force --node 192.168.0.220{ENDF}

    Forced import of Pool-0 with missing write-log device.

    {LG}%(prog)s import --pool Pool-0 --force --ignore_missing_write_log --node 192.168.0.220{ENDF}

    Forced import of Pool-0 in recovery mode for a non-importable pool.
    Attempt to return the pool to an importable state by discarding the last few transactions.
    Not all damaged pools can be recovered by using this option.
    If successful, the data from the discarded transactions is irretrievably lost.

    {LG}%(prog)s import --pool Pool-0 --force --recovery_import --node 192.168.0.220{ENDF}

    Forced import of Pool-0 in recovery mode and missing write-log device.

    {LG}%(prog)s import --pool Pool-0 --force --recovery_import --ignore_missing_write_log --node 192.168.0.220{ENDF}

    Forced import of Pool-0 in recovery mode and ignore unfinished resilver.

    {LG}%(prog)s import --pool Pool-0 --force --recovery_import --ignore_unfinished_resilver --node 192.168.0.220{ENDF}


{} {BOLD}Export pool{END}:

    Export pools. If the node belongs to cluster, export given pool in cluster.

    {LG}%(prog)s export --pool Pool-0 --node 192.168.0.220{ENDF}
    {LG}%(prog)s export --pool Pool-0 Pool-1 Pool-2 --node 192.168.0.220{ENDF}

    Export with optional 5 seconds delay.

    {LG}%(prog)s export --pool Pool-0 --delay 5 --node 192.168.0.220{ENDF}


{} {BOLD}Shutdown{END} three JovianDSS servers using default port but non default password,

    {LG}%(prog)s --pswd password shutdown --nodes 192.168.0.220 192.168.0.221 192.168.0.222{ENDF}

    or with IP range syntax "..".

    {LG}%(prog)s --pswd password shutdown --node 192.168.0.220..222{ENDF}

    Shutdown with optional 10 seconds delay.

    {LG}%(prog)s shutdown --delay 10 --node 192.168.0.220{ENDF}


{} {BOLD}Reboot{END} single JovianDSS server.

    {LG}%(prog)s reboot --node 192.168.0.220{ENDF}

    Forced reboot with optional 10 seconds delay.

    {LG}%(prog)s reboot --force --delay 10 --node 192.168.0.220{ENDF}

    The forced reboot can be used as hard-reset equivalent for deployment tests.
    NOTE: The shutdown command does not support forced option.
    Please use reboot command if hard-reset equivalent is required.


{} {BOLD}Set host name{END} to "node220", server name to "server220" and server description to "jdss220".

    {LG}%(prog)s set_host --host node220 --server server220 --description jdss220 --node 192.168.0.220{ENDF}


{} {BOLD}Set timezone and NTP-time{END} with default NTP servers.

    {LG}%(prog)s set_time --timezone America/New_York --node 192.168.0.220{ENDF}
    {LG}%(prog)s set_time --timezone America/Chicago --node 192.168.0.220{ENDF}
    {LG}%(prog)s set_time --timezone America/Los_Angeles --node 192.168.0.220{ENDF}
    {LG}%(prog)s set_time --timezone Asia/Tokyo --node 192.168.0.220{ENDF}
    {LG}%(prog)s set_time --timezone Europe/Amsterdam --node 192.168.0.220{ENDF}
    {LG}%(prog)s set_time --timezone Europe/Berlin --node 192.168.0.220{ENDF}

    Set NTP servers only.

    {LG}%(prog)s set_time --ntp_servers 0.pool.ntp.org 1.pool.ntp.org --node 192.168.0.220{ENDF}


{} {BOLD}Set new IP settings{END} for eth0 and set gateway-IP and set eth0 as default gateway.

    Missing netmask option will set default 255.255.255.0.

    {LG}%(prog)s network --nic eth0 --new_ip 192.168.0.80 --new_gw 192.168.0.1 --node 192.168.0.220{ENDF}

    Setting new DNS only,

    {LG}%(prog)s network --new_dns 192.168.0.1 --node 192.168.0.220{ENDF}

    or with 2 DNS servers.

    {LG}%(prog)s network --new_dns 192.168.0.1 192.168.100.254 --node 192.168.0.220{ENDF}

    Setting new gateway only. The default gateway will be set automatically.

    {LG}%(prog)s network --nic eth0 --new_gw 192.168.0.1 --node 192.168.0.220{ENDF}


{} {BOLD}Create bond{END} examples. Bond types: balance-rr, active-backup.

    Default = active-backup.

    {LG}%(prog)s create_bond --bond_nics eth0 eth1 --new_ip 192.168.0.80 --node 192.168.0.80{ENDF}
    {LG}%(prog)s create_bond --bond_nics eth0 eth1 --new_ip 192.168.0.80 --new_gw 192.168.0.1 --node 192.168.0.80{ENDF}
    {LG}%(prog)s create_bond --bond_nics eth0 eth1 --bond_type active-backup --new_ip 192.168.0.80 --new_gw 192.168.0.1 --node 192.168.0.80{ENDF}


{} {BOLD}Delete bond{END}.

    {LG}%(prog)s delete_bond --nic bond0 --node 192.168.0.80{ENDF}


{} {BOLD}Bind cluster{END}. Bind node-b (192.168.0.81) with node-a (192.168.0.80).

    RESTapi user = admin, RESTapi password = password, node-b GUI password = admin.

    {LG}%(prog)s bind_cluster --user admin --pswd password --bind_node_password admin --node 192.168.0.80 192.168.0.81{ENDF}


{} {BOLD}Disconnect cluster{END}. Disconnect (Un-Bind) cluster nodes: node-a (192.168.0.80), node-b (192.168.0.81).

    After disconnect command is completed, the cluster setup is deleted.
    The disconnect can be done while cluster is running in production,
    as after disconnect both cluster nodes will continue to run all services as single nodes.
    Before disconnect it is recommended to take screenshots of the cluster configuration,
    so it will be easy to bind both nodes back.

    RESTapi user = admin, RESTapi password = password, node-b GUI password = admin.

    {LG}%(prog)s disconnect_cluster --user admin --pswd password --bind_node_password admin --nodes 192.168.0.80 192.168.0.81{ENDF}

    If user and passwords are set to “admin”, the credential options can be omitted:
    
    {LG}%(prog)s disconnect_cluster --nodes 192.168.0.80 192.168.0.81{ENDF}


{} {BOLD}Add ring{END}. Add second ring to the cluster.

    RESTapi user = admin, RESTapi password = password, node-b GUI password = admin.
    The second ring to be set on bond2 on first node and also on bond2 on the second cluster node.

    {LG}%(prog)s add_ring --user admin --pswd password --bind_node_password admin --ring_nics bond2 bond2 --node 192.168.0.80{ENDF}

    Same, but using default user & password.

    {LG}%(prog)s add_ring --ring_nics bond2 bond2 --node 192.168.0.80{ENDF}


{} {BOLD}Set HA-cluster ping nodes{END}.

    RESTapi user = administrator, RESTapi password = password, netmask = 255.255.0.0.

    {LG}%(prog)s set_ping_nodes --user administrator --pswd password --netmask 255.255.0.0 --ping_nodes 192.168.0.240 192.168.0.241 192.168.0.242 --node 192.168.0.80{ENDF}

    Same, but with defaults: user = admin, password = admin, netmask = 255.255.255.0.

    {LG}%(prog)s set_ping_nodes --ping_nodes 192.168.0.240 192.168.0.241 192.168.0.242 --node 192.168.0.80{ENDF}


{} {BOLD}Set HA-cluster mirror path{END}. Please enter space separated NICs, the first NIC must be from the same node as the specified access IP.

    {LG}%(prog)s set_mirror_path --mirror_nics eth4 eth4 --node 192.168.0.82{ENDF}


{} {BOLD}Create VIP (Virtual IP){END} examples.

    {LG}%(prog)s create_vip --pool Pool-0 --vip_name vip21 --vip_nics eth2 eth2 --vip_ip 192.168.21.100 --vip_mask 255.255.0.0 --node 192.168.0.80{ENDF}
    {LG}%(prog)s create_vip --pool Pool-0 --vip_name vip31 --vip_nics eth2 --vip_ip 192.168.31.100 --node 192.168.0.80{ENDF}

    If cluster is configured both vip_nics must be provided.
    With single node (no cluster) only first vip_nic specified will be used.
    The second vip_nic (if specified) will be ignored.
    Default vip_mask = 255.255.255.0.


{} {BOLD}Start HA-cluster{END}. Please enter first node IP address only.

    {LG}%(prog)s start_cluster --node 192.168.0.82{ENDF}


{} {BOLD}Stop HA-cluster{END}. Please enter first node IP address only.

    {LG}%(prog)s stop_cluster --node 192.168.0.82{ENDF}


{} {BOLD}Move (failover){END} given pool.

    The current active node of given pool will be found and pool will be moved to passive node
    with optional delay in seconds.

    {LG}%(prog)s move --pool Pool-0 --delay 120 --node 192.168.0.82{ENDF}


{} {BOLD}Create storage resource{END}. Creates iSCSI target with volume (zvol) or SMB/NFS share with dataset.

    Defaults are: size = 1TB, blocksize = 16KB, recordsize = 1MB, provisioning = thin, volume = auto, target = auto, share_name = auto.
    The blocksize or recordsize can be: 4KB, 8KB, 16KB, 32KB, 64KB, 128KB, 256KB, 512KB, 1MB.

    Example for iSCSI target with specified volume, target, size, blocksize and provisioning.

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type iscsi --volume zvol00 --target iqn.2018-09:target0 --size 1TB --blocksize 64KB --provisioning thin --node 192.168.0.220{ENDF}

    If cluster name is specified, it will be used in the target name. Next examples will create both the same target name.

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type iscsi --cluster ha-00 --node 192.168.0.220{ENDF}
    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type iscsi --volume zvol00 --target iqn.2018-09:target0 --cluster ha-00 --node 192.168.0.220{ENDF}

    With missing --target argument, it will produce auto-target name based on the host name.

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type iscsi --node 192.168.0.220{ENDF}

    By default primarycache and secondarycache is set to all. It can be disabled or set to cache metadata only:

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type iscsi --primarycache metadata --secondarycache none --node 192.168.0.220{ENDF}

    If sync (Write Cache sync requests) is not provided the default is set, which is "always" for zvols and "standard" for datasets. Here the sync is set to "disabled".

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type iscsi --sync disabled --cluster ha-00 --node 192.168.0.220{ENDF}

    Example for SMB share with dataset, using defaults (volume = auto, share_name = auto, sync = standard).

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type smb --node 192.168.0.220{ENDF}

    Example for SMB share with dataset, using specified volume, recordsize, sync and share_name.

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type smb --volume vol00 --recordsize 128KB --sync always --share_name data --node 192.168.0.220{ENDF}

    Example with specified quota and reservation.

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type smb --quota 100GB --reservation 50GB --node 192.168.0.220{ENDF}

    Example for multi-resource with --quantity option, starting consecutive number from zero (default),

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type iscsi --quantity 5 --node 192.168.0.220{ENDF}
    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type smb nfs --quantity 5 --node 192.168.0.220{ENDF}

    and multi-resource with --quantity option, but starting consecutive number with 50 and increment 10.

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type iscsi --quantity 5 --start_with 10 --increment 10 --node 192.168.0.220{ENDF}
    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type smb nfs --quantity 5 --start_with 10 --increment 10 --node 192.168.0.220{ENDF}

    To attach more than single zvol to a target, use --zvols_per_target option.
    This example will create 3 targets with 2 zvols each with following auto-numbering:
    (vol 10,target 10),(vol 11,target 10),(vol 12,target 11),(vol 13,target 11),(vol 14,target 12),(vol 15,target 12).

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type iscsi --quantity 3 --start_with 10 --zvols_per_target 2 --node 192.168.0.220{ENDF}

    This example will create 2 targets with 4 volumes each with following auto-numbering:
    (vol 100,target 100),(vol 101,target 100),(vol 102,target 100),(vol 103,target 100),
    (vol 200,target 200),(vol 201,target 200),(vol 202,target 200),(vol 203,target 200).

    {LG}%(prog)s create_storage_resource --pool Pool-0 --storage_type iscsi --quantity 2 --start_with 100 --increment 100 --zvols_per_target 4 --node 192.168.0.220{ENDF}


{} {BOLD}Modify volumes settings{END}. Modifiy volume (SAN) or dataset (NAS) setting.

    Current version modify only: Write cache logging (sync) settings, quota and reservation for datasets (NAS)
    and volume size for volumes (SAN).

    {LG}%(prog)s modify_volume --pool Pool-0 --volume zvol00 --sync always --node 192.168.0.220{ENDF}
    {LG}%(prog)s modify_volume --pool Pool-0 --volume zvol00 --sync disabled --node 192.168.0.220{ENDF}

    {LG}%(prog)s modify_volume --pool Pool-0 --volume vol00 --sync always --node 192.168.0.220{ENDF}
    {LG}%(prog)s modify_volume --pool Pool-0 --volume vol00 --sync standard --node 192.168.0.220{ENDF}
    {LG}%(prog)s modify_volume --pool Pool-0 --volume vol00 --sync disabled --node 192.168.0.220{ENDF}

    Modify quota and reservation.

    {LG}%(prog)s modify_volume --pool Pool-0 --volume vol00 --quota 200GB --reservation 80GB --node 192.168.0.220{ENDF}

    Modify SAN volume size in human readable format i.e. 100GB, 1TB, etc.
    New size must be bigger than current size, but not bigger than double of current size.

    {LG}%(prog)s modify_volume --pool Pool-0 --volume zvol00 --new_size 1024 GB --node 192.168.0.220{ENDF}


{} {BOLD}Attach volume to iSCSI target{END}.

    {LG}%(prog)s attach_volume_to_iscsi_target --pool Pool-0 --volume zvol00 --target iqn.2019-06:ha-00.target0 --node 192.168.0.220{ENDF}


{} {BOLD}Detach volume from iSCSI target{END}.

    {LG}%(prog)s detach_volume_from_iscsi_target --pool Pool-0 --volume zvol00 --target iqn.2019-06:ha-00.target0 --node 192.168.0.220{ENDF}


{} {BOLD}Detach disk from pool{END}.

    Detach disk from pool works with mirrored vdevs
    or with disks in raidz vdevs which are during or stopped replace process.

    {LG}%(prog)s detach_disk_from_pool --pool Pool-0 --disk_wwn wwn-0x5000c5008574a736 --node 192.168.0.220{ENDF}


{} {BOLD}Remove (delete) disk from pool{END}.

    Only spare, single log and cache disks can be removed from pool.

    {LG}%(prog)s remove_disk_from_pool --pool Pool-0 --disk_wwn wwn-0x5000c5008574a736 --node 192.168.0.220{ENDF}


{} {BOLD}Add read cache disk to pool{END}.

    Only single read cache disk can be add a time.

    {LG}%(prog)s add_read_cache_disk --pool Pool-0 --disk_wwn wwn-0x5000c5008574a736 --node 192.168.0.220{ENDF}


{} {BOLD}Scrub{END} start|stop|status.

    Scrub all pools. If the node belongs to cluster, scrub all pools in cluster.

    {LG}%(prog)s scrub --node 192.168.0.220{ENDF}

    Scrub on specified pools only.

    {LG}%(prog)s scrub --pool Pool-0 --node 192.168.0.220{ENDF}
    {LG}%(prog)s scrub --pool Pool-0 Pool-1 Pool-2 --node 192.168.0.220{ENDF}

    Stop scrub on all pools.

    {LG}%(prog)s scrub --scrub_action stop --node 192.168.0.220{ENDF}

    Scrub status on all pools.

    {LG}%(prog)s scrub --scrub_action status --node 192.168.0.220{ENDF}


{} {BOLD}Set scrub scheduler{END}.

    By default the command searches all pools on node or cluster (if configured) and set default schedule: every month at 0:15 AM.
    Every pool will be set on different month day.

    {LG}%(prog)s set_scrub_scheduler --node 192.168.0.220{ENDF}

    Set default schedule on Pool-0 and Pool-1 only.

    {LG}%(prog)s set_scrub_scheduler --pool Pool-0 Pool-1 --node 192.168.0.220{ENDF}

    Set schedule every week on Monday at 1:10 AM on Pool-0 only.

    {LG}%(prog)s set_scrub_scheduler --pool Pool-0 --day_of_the_month * --day_of_the_week 1 --hour 1 --minute 10 --node 192.168.0.220{ENDF}

    Set schedule every day at 2:30 AM on Pool-0 only.

    {LG}%(prog)s set_scrub_scheduler --pool Pool-0 --day_of_the_month * --hour 2 --minute 30 --node 192.168.0.220{ENDF}

    Set schedule every second day at 21:00 (9:00 PM) on Pool-0 only.

    {LG}%(prog)s set_scrub_scheduler --pool Pool-0 --day_of_the_month */2 --hour 21 --minute 0 --node 192.168.0.220{ENDF}

    {BOLD}TIP:{END}
    Quick schedule params check via browser on {BOLD}Pool-0{END} on {BOLD}192.168.0.220{END}:

    {LG}{BOLD}https:{END}//{BOLD}192.168.0.220{END}:82/api/v3/pools/{BOLD}Pool-0{END}/scrub/scheduler{ENDF}


{} {BOLD}Get Destination Flag{END}.

    Show whether the ODP destination flag is enabled or disabled for a zvol or NAS dataset.
    The command detects the resource type from the pool and volume name.

    {LG}%(prog)s get_destination_flag --pool Pool-0 --volume vol01 --node 192.168.0.220{ENDF}


{} {BOLD}Set Destination Flag{END}.

    Enable or disable the ODP destination flag for a zvol or NAS dataset. The command detects the
    resource type and reads the flag again to verify the change.

    {LG}%(prog)s set_destination_flag --pool Pool-0 --volume vol01 --destination_flag enable --node 192.168.0.220{ENDF}
    {LG}%(prog)s set_destination_flag --pool Pool-0 --volume vol01 --destination_flag disable --node 192.168.0.220{ENDF}

    Disabling uses the REST API v4 `/detach` endpoint to detach the resource from ODP.
    The source can no longer send backups to that resource after detachment.


{} {BOLD}Initialize{END} start|cancel|suspend.

    Initialize all pools. If the node belongs to cluster, initialize all pools in cluster.

    {LG}%(prog)s initialize --node 192.168.0.220{ENDF}

    Initialize on specified pools only.

    {LG}%(prog)s initialize --pool Pool-0 --node 192.168.0.220{ENDF}
    {LG}%(prog)s initialize --pool Pool-0 Pool-1 Pool-2 --node 192.168.0.220{ENDF}

    Stop initialize scrub on all pools.

    {LG}%(prog)s initialize --initialize_action cancel --node 192.168.0.220{ENDF}

    Suspend initialize on all pools.

    {LG}%(prog)s initialize --initialize_action suspend --node 192.168.0.220{ENDF}


    Note: The pool initialize function requires up30 or newer. The initialize progress can be checked in inspect or logs.

   
{} {BOLD}Generate factory setup files for batch setup{END}.

    It creates and overwrites (if previously created) batch setup files.
    Setup files need to be edited and changed to required setup accordingly.
    For single node setup single node ip address can be specified.
    For cluster, both cluster nodes ip addresses, so it will create setup file for every node.

    {LG}%(prog)s create_factory_setup_files --nodes 192.168.0.80 192.168.0.81{ENDF}
    {LG}%(prog)s create_factory_setup_files --nodes 192.168.0.80 192.168.0.81 --ping_nodes 192.168.0.30 192.168.0.40 --mirror_nics bond1 bond1{ENDF}
    {LG}%(prog)s create_factory_setup_files --nodes 192.168.0.80..81 --ping_nodes 192.168.0.30 192.168.0.40 --mirror_nics eth4 eth4 --new_gw 192.168.0.1 --new_dns 192.168.0.1{ENDF}


{} {BOLD}Execute factory setup files for batch setup{END}.

    This example runs setup for nodes 192.168.0.80 and 192.168.0.81.
    Both nodes need to be fresh rebooted with factory defaults: eth0 = 192.168.0.220.
    First only one node must be started. Once booted, the RESTapi must be enabled via GUI.
    The batch setup will start to configure first node.
    Now, the second node can be booted.
    Once the second node is up, the RESTapi must also be enabled via GUI.

    {LG}%(prog)s batch_setup --setup_files api_setup_single_node_80.txt api_setup_single_node_81.txt api_setup_cluster_80.txt{ENDF}
    {LG}%(prog)s batch_setup --setup_files api_test_cluster_80.txt{ENDF}


{} {BOLD}Product activation{END}.

    {LG}%(prog)s activate --online --node 192.168.0.220{ENDF}

    Sends online Product Activation request.
	On-line activation requires an internet connection.
    Note: The off-line activation is not implemented yet.


{} {BOLD}Download current system settings{END}.

    {LG}%(prog)s download_settings --directory C:\Downloads --nodes 192.168.0.220 192.168.0.221{ENDF}

    It generates current system settings and download to provided directory.
    More than one node is supported. If the --directory option is missing,
    the settings file will be saved in the current directory.

    {LG}%(prog)s download_settings --keep_settings --node 192.168.0.220{ENDF}

    The just generated and downloaded settings are NOT preserved in the storage node by default.
    The just generated and downloaded settings will be preserved if --keep_settings option is provided.


{} {BOLD}Print system info{END}.

    {LG}%(prog)s info --node 192.168.0.220{ENDF}
    {LG}%(prog)s info --json --node 192.168.0.220{ENDF}

    The info command lists system information together with only the most recent snapshots.
    In order to list all snapshots use --all_snapshots option,

    {LG}%(prog)s info --all_snapshots --node 192.168.0.220{ENDF}

    or just --all.

    {LG}%(prog)s info --all --node 192.168.0.220{ENDF}


{} {BOLD}Print only snapshot info{END}.

    {LG}%(prog)s list_snapshots --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_snapshots --json --node 192.168.0.220{ENDF}

    The list_snapshots command lists only the most recent snapshots.
    In order to list all snapshots use --all_snapshots option,
    In order to list all dataset (NAS) snapshots use --all_dataset_snapshots option,
    In order to list all zvol (SAN) snapshots use --all_zvol_snapshots option,

    {LG}%(prog)s list_snapshots --all_snapshots --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_snapshots --all_dataset_snapshots --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_snapshots --all_zvol_snapshots --node 192.168.0.220{ENDF}


    Note: If you want complete system information, please use the info command instead.


{} {BOLD}Enable/disable CLI access{END}.

    {LG}%(prog)s cli --enable  --node 192.168.0.220{ENDF}
    {LG}%(prog)s cli --disable --node 192.168.0.220{ENDF}

    The cli --enable will set default password "admin" and default port 22223


{} {BOLD}List ODP tasks{END}.

    Show configured tasks on the specified node, including their enabled state and retention plans.

    {LG}%(prog)s list_odp_tasks --node 192.168.0.220{ENDF}


{} {BOLD}Get ODP task{END}.

    Show the complete task configuration as formatted JSON. Use the task name from list_odp_tasks.

    {LG}%(prog)s get_odp_task --task_name Pool-0/vol01 --node 192.168.0.220{ENDF}



{} {BOLD}Set ODP task state{END}.

    Enable or disable one ODP task, or all ODP tasks on the specified node.
    The command reads the task configuration again to verify the requested state.
    Enabling all tasks also enables tasks that were previously disabled.

    {LG}%(prog)s set_odp_task_state --task_name Pool-0/vol01 --state disable --node 192.168.0.220{ENDF}
    {LG}%(prog)s set_odp_task_state --task_name Pool-0/vol01 --state enable --node 192.168.0.220{ENDF}
    {LG}%(prog)s set_odp_task_state --all --state disable --node 192.168.0.220{ENDF}
    {LG}%(prog)s set_odp_task_state --all --state enable --node 192.168.0.220{ENDF}


{} {BOLD}Restart ODP tasks{END}.

    Restart all ODP tasks on the specified node using the REST API restart operation.

    {LG}%(prog)s restart_odp_tasks --all --node 192.168.0.220{ENDF}


{} {BOLD}Create volume without export{END}.

    Create a zvol or NAS dataset on the specified node without exporting it.
    For zvols, use --size, --blocksize and --provisioning. For datasets, use
    --recordsize, --quota and --reservation.

    {LG}%(prog)s create_volume --type zvol --pool Pool-0 --volume zvol01 --size 1GB --node 192.168.0.220{ENDF}
    {LG}%(prog)s create_volume --type dataset --pool Pool-0 --volume vol01 --recordsize 128KB --node 192.168.0.220{ENDF}


{} {BOLD}Read disk SMART data{END}.

    Show the last reported SMART result for each disk, including any SMART read error.
    Use --disk_id with an ID from the list to display the full SMART data as JSON.

    {LG}%(prog)s disk_health --node 192.168.0.220{ENDF}
    {LG}%(prog)s disk_health --node 192.168.0.220 --disk_id wwn-0x5000039fdadcc2f6{ENDF}


{} {BOLD}List disks{END}.

    List disks with device name, model, serial number, size and disk ID.
    Copy a disk ID from the table into disk_health --disk_id to read its SMART details.

    {LG}%(prog)s list_disks --node 192.168.0.220{ENDF}


{} {BOLD}Download logs{END}.

    Download the node's log package to --directory, or to the current directory if omitted.
    The filename includes the node IP address. The extension follows the archive format.

    {LG}%(prog)s download_logs --node 192.168.0.220 --directory Downloads{ENDF}


{} {BOLD}List iSCSI sessions{END}.

    List active iSCSI sessions for a pool, or for a single target in that pool.
    Use --target with the full target name to limit the results.

    {LG}%(prog)s list_iscsi_sessions --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s list_iscsi_sessions --node 192.168.0.220 --pool Pool-0 --target iqn.2019-06:ha-00.target0{ENDF}


{} {BOLD}Create ODP task{END}.

    Create an ODP task with one source and one destination. Use pool/resource names.
    A remote destination can be written as IP:PORT/pool/resource.
    Quote the retention plans. By default, --retention applies to both resources.
    Use --retention_dst to set a different plan for the destination.
    The destination must already be marked for ODP. The saved configuration is printed as JSON.

    {LG}%(prog)s create_odp_task --node 192.168.0.220 --source Pool-0/vol01 --destination Pool-1/vol01-backup --retention "1day=>1hour"{ENDF}
    {LG}%(prog)s create_odp_task --node 192.168.0.220 --source Pool-0/vol01 --destination Pool-1/vol01-backup --retention "1day=>1hour" --retention_dst "3days=>6hours"{ENDF}


{} {BOLD}Modify ODP task retention{END}.

    Change the source plan with --retention, the destination plan with --retention_dst, or both.
    If the task has multiple destinations, use --destination to select an existing destination.
    Quote the retention plans. The saved configuration is printed as JSON.

    {LG}%(prog)s modify_odp_task --node 192.168.0.220 --task_name Pool-0/vol01 --retention "1day=>1hour" --retention_dst "3days=>6hours"{ENDF}


{} {BOLD}Create a named snapshot{END}.

    Create a named snapshot of a zvol or NAS dataset. The resource type is detected automatically.

    {LG}%(prog)s create_snapshot --node 192.168.0.220 --pool Pool-0 --volume zvol01 --snapshot before-upgrade{ENDF}
    {LG}%(prog)s create_snapshot --node 192.168.0.220 --pool Pool-0 --volume vol01 --snapshot before-upgrade{ENDF}


{} {BOLD}Preview or perform a snapshot rollback{END}.

    Preview which snapshots and clones would be affected by a rollback.
    Show the counts reported by REST API and names when they can be matched to those counts.
    Use --preview for a read-only estimate or --confirm to perform the rollback.
    A confirmed rollback can discard newer snapshots, clones and changes to the resource.
    For NAS datasets, the rollback request asks the node to keep existing shares.

    {LG}%(prog)s rollback_snapshot --preview --node 192.168.0.220 --pool Pool-0 --volume vol01 --snapshot before-upgrade{ENDF}
    {LG}%(prog)s rollback_snapshot --confirm --node 192.168.0.220 --pool Pool-0 --volume vol01 --snapshot before-upgrade{ENDF}


{} {BOLD}Delete a volume{END}.

    Delete the named zvol or NAS dataset. This operation requires --confirm.
    The command refuses to delete resources with snapshots and does not request recursive deletion.
    It checks the pool's resource list after deletion.

    {LG}%(prog)s delete_volume --node 192.168.0.220 --pool Pool-0 --volume zvol01 --confirm{ENDF}
    {LG}%(prog)s delete_volume --node 192.168.0.220 --pool Pool-0 --volume vol01 --confirm{ENDF}


{} {BOLD}Restore settings from backup{END}.

    Restore a local .cnf backup on one node. Choose --scope system, storage or both.
    This operation changes the node configuration and requires --confirm.
    The uploaded backup remains available on the node.

    {LG}%(prog)s restore_settings --node 192.168.0.220 --settings_file backup.cnf --scope system --confirm{ENDF}
    {LG}%(prog)s restore_settings --node 192.168.0.220 --settings_file backup.cnf --scope storage --confirm{ENDF}
    {LG}%(prog)s restore_settings --node 192.168.0.220 --settings_file backup.cnf --scope both --confirm{ENDF}


{} {BOLD}Generate README{END}.

    Generate README.md from the CLI help in the specified directory.
    This command overwrites README.md in that directory.

    {LG}%(prog)s generate_readme --directory .{ENDF}


{} {BOLD}Delete a named snapshot{END}.

    Delete one named snapshot of a zvol or NAS dataset. The resource type is detected automatically.
    This operation requires --confirm and does not request recursive deletion.

    {LG}%(prog)s delete_snapshot --node 192.168.0.220 --pool Pool-0 --volume zvol01 --snapshot before-upgrade --confirm{ENDF}
    {LG}%(prog)s delete_snapshot --node 192.168.0.220 --pool Pool-0 --volume vol01 --snapshot before-upgrade --confirm{ENDF}


{} {BOLD}Delete an ODP task{END}.

    Delete one ODP replication task by its full name. This operation requires --confirm.
    Use list_odp_tasks to find the task name. The command checks the list after deletion.

    {LG}%(prog)s delete_odp_task --node 192.168.0.220 --task_name Pool-0/vol01 --confirm{ENDF}


{} {BOLD}List volumes{END}.

    List zvols and NAS datasets in one pool. Use --json to return an array with sizes in bytes.

    {LG}%(prog)s list_volumes --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s list_volumes --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}List pools{END}.

    List pools on one node with their health, size and available capacity.
    Use --json to return an array with capacities in bytes.

    {LG}%(prog)s list_pools --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_pools --node 192.168.0.220 --json{ENDF}

{} {BOLD}List shares{END}.

    List NAS shares in one pool with their dataset paths and SMB and NFS status.
    Use --json to return an array.

    {LG}%(prog)s list_shares --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s list_shares --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}List iSCSI targets{END}.

    List iSCSI targets and their pools on one node. Use --json to return an array.

    {LG}%(prog)s list_iscsi_targets --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_iscsi_targets --node 192.168.0.220 --json{ENDF}

{} {BOLD}List iSCSI LUNs{END}.

    List iSCSI LUNs with their pools, targets, LUN numbers and zvol names.
    Use --json to return an array.

    {LG}%(prog)s list_iscsi_luns --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_iscsi_luns --node 192.168.0.220 --json{ENDF}

{} {BOLD}List Fibre Channel targets{END}.

    List Fibre Channel target ports on one node, including WWN, alias and status.
    Use --json to return an array.

    {LG}%(prog)s list_fc_targets --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_fc_targets --node 192.168.0.220 --json{ENDF}

{} {BOLD}List Fibre Channel LUNs{END}.

    List Fibre Channel LUN mappings by pool and FC group on one node.
    Use --json to return an array.

    {LG}%(prog)s list_fc_luns --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_fc_luns --node 192.168.0.220 --json{ENDF}

{} {BOLD}List Fibre Channel groups{END}.

    List Fibre Channel groups by pool with their aliases and active status.
    Use --json to return an array.

    {LG}%(prog)s list_fc_groups --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_fc_groups --node 192.168.0.220 --json{ENDF}

{} {BOLD}List Fibre Channel initiators{END}.

    List configured Fibre Channel initiators by pool on one node, with their WWNs and aliases.
    Use --json to return an array.

    {LG}%(prog)s list_fc_initiators --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_fc_initiators --node 192.168.0.220 --json{ENDF}

{} {BOLD}List iSCSI initiators{END}.

    List iSCSI initiators with active sessions on one node and the targets they are connected to.
    Use --json to return an array.

    {LG}%(prog)s list_iscsi_initiators --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_iscsi_initiators --node 192.168.0.220 --json{ENDF}

{} {BOLD}List iSCSI portals{END}.

    List configured iSCSI target portal bindings by pool, with assigned virtual IP addresses.
    Targets without a virtual IP restriction are shown as unrestricted.
    Use --json to return an array.

    {LG}%(prog)s list_iscsi_portals --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_iscsi_portals --node 192.168.0.220 --json{ENDF}

{} {BOLD}List virtual IPs{END}.

    List configured virtual IP addresses by pool on one node. Use --json to return an array.

    {LG}%(prog)s list_vips --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_vips --node 192.168.0.220 --json{ENDF}

{} {BOLD}List network interfaces{END}.

    List network interfaces on one node with their type, IP address, netmask, MAC address and operational state.
    Use --json to return an array.

    {LG}%(prog)s list_network_interfaces --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_network_interfaces --node 192.168.0.220 --json{ENDF}

{} {BOLD}List network routes{END}.

    List configured static routes on one node with their destination, netmask, gateway and interface.
    Use --json to return an array.

    {LG}%(prog)s list_network_routes --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_network_routes --node 192.168.0.220 --json{ENDF}

{} {BOLD}List DNS servers{END}.

    List configured DNS server addresses on one node in configuration order.
    Use --json to return an array of addresses.

    {LG}%(prog)s list_dns_servers --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_dns_servers --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get default gateway{END}.

    Show the default gateway interface and address on one node.
    Use --json to return an object.

    {LG}%(prog)s get_default_gateway --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_default_gateway --node 192.168.0.220 --json{ENDF}

{} {BOLD}List NTP servers{END}.

    List configured NTP servers on one node in configuration order.
    Use --json to return an array of server names or addresses.

    {LG}%(prog)s list_ntp_servers --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_ntp_servers --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get time zone{END}.

    Show the configured time zone on one node. Use --json to return an object.

    {LG}%(prog)s get_timezone --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_timezone --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get system time{END}.

    Show the current system time on one node in UTC. Use --json to return an object.

    {LG}%(prog)s get_system_time --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_system_time --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get NTP status{END}.

    Show whether the NTP daemon is enabled on one node. Use --json to return an object.

    {LG}%(prog)s get_ntp_status --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_ntp_status --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get host name{END}.

    Show the configured host name on one node. Use --json to return an object.

    {LG}%(prog)s get_hostname --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_hostname --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get server name{END}.

    Show the configured server name on one node. Use --json to return an object.

    {LG}%(prog)s get_server_name --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_server_name --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get server description{END}.

    Show the configured server description on one node. Use --json to return an object.

    {LG}%(prog)s get_server_description --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_server_description --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get product version{END}.

    Show the JovianDSS software version on one node. Use --json to return an object.

    {LG}%(prog)s get_product_version --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_product_version --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get serial number{END}.

    Show the JovianDSS serial number on one node. Use --json to return an object.

    {LG}%(prog)s get_serial_number --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_serial_number --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get license status{END}.

    Show the JovianDSS activation status, license type and days until activation expires.
    Use --json to return an object.

    {LG}%(prog)s get_license_status --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_license_status --node 192.168.0.220 --json{ENDF}

{} {BOLD}List support plans{END}.

    List JovianDSS support plans on one node with their providers and validity periods in UTC.
    Use --json to return an array.

    {LG}%(prog)s list_support_plans --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_support_plans --node 192.168.0.220 --json{ENDF}

{} {BOLD}List license extensions{END}.

    List applied JovianDSS license extensions with their types and values.
    Use --json to return an array.

    {LG}%(prog)s list_license_extensions --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_license_extensions --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get license agreement status{END}.

    Show whether the JovianDSS license agreement has been accepted on one node.
    Use --json to return an object.

    {LG}%(prog)s get_license_agreement --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_license_agreement --node 192.168.0.220 --json{ENDF}

{} {BOLD}List cluster nodes{END}.

    List nodes reported by the specified node, with their addresses, status and reachability.
    Use --json to return an array.

    {LG}%(prog)s list_cluster_nodes --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_cluster_nodes --node 192.168.0.220 --json{ENDF}

{} {BOLD}List cluster resources{END}.

    List cluster pools with their IDs, node IDs, status and management state.
    Use --json to return an array.

    {LG}%(prog)s list_cluster_resources --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_cluster_resources --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get cluster status{END}.

    Show the cluster status and whether the cluster is enabled.
    Use --json to return an object.

    {LG}%(prog)s get_cluster_status --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_cluster_status --node 192.168.0.220 --json{ENDF}

{} {BOLD}List cluster rings{END}.

    List cluster rings with their IDs, status and interfaces assigned to each node.
    Use --json to return an array.

    {LG}%(prog)s list_cluster_rings --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_cluster_rings --node 192.168.0.220 --json{ENDF}

{} {BOLD}List cluster ping nodes{END}.

    List addresses monitored by the cluster and their status on each node.
    Use --json to return an array.

    {LG}%(prog)s list_cluster_ping_nodes --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_cluster_ping_nodes --node 192.168.0.220 --json{ENDF}

{} {BOLD}List cluster remote disk paths{END}.

    List remote disk paths with the interface and status on each cluster node.
    Use --json to return an array.

    {LG}%(prog)s list_cluster_remote_disk_paths --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_cluster_remote_disk_paths --node 192.168.0.220 --json{ENDF}

{} {BOLD}List cluster remote disks{END}.

    List remote cluster disks reported with iSCSI origin in the node disk inventory.
    Use --json to return an array.

    {LG}%(prog)s list_cluster_remote_disks --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_cluster_remote_disks --node 192.168.0.220 --json{ENDF}

{} {BOLD}List cluster local disks{END}.

    List disks reported with local origin in the specified node disk inventory.
    Use --json to return an array.

    {LG}%(prog)s list_cluster_local_disks --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_cluster_local_disks --node 192.168.0.220 --json{ENDF}

{} {BOLD}List cluster shared disks{END}.

    List disks reported as local and present on the specified node and at least one cluster peer.
    Match disks by ID. Use --json to return an array.

    {LG}%(prog)s list_cluster_shared_disks --node 192.168.0.220{ENDF}
    {LG}%(prog)s list_cluster_shared_disks --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get cluster ping node policy{END}.

    Show the configured cluster ping node policy. Use --json to return an object.

    {LG}%(prog)s get_cluster_ping_nodes_policy --node 192.168.0.220{ENDF}
    {LG}%(prog)s get_cluster_ping_nodes_policy --node 192.168.0.220 --json{ENDF}

{} {BOLD}Get cluster node details{END}.

    Show details for a node ID reported by list_cluster_nodes. Use --json to return an object.

    {LG}%(prog)s get_cluster_node --node 192.168.0.220 --node_id 51af01a0{ENDF}
    {LG}%(prog)s get_cluster_node --node 192.168.0.220 --node_id 51af01a0 --json{ENDF}

{} {BOLD}List cluster node interfaces{END}.

    List network interfaces for a node ID reported by list_cluster_nodes.
    Use --json to return an array.

    {LG}%(prog)s list_cluster_node_interfaces --node 192.168.0.220 --node_id 51af01a0{ENDF}
    {LG}%(prog)s list_cluster_node_interfaces --node 192.168.0.220 --node_id 51af01a0 --json{ENDF}

{} {BOLD}List cluster node pools{END}.

    List pools for a node ID reported by list_cluster_nodes, with health and capacities.
    Use --json to return an array with capacities in bytes.

    {LG}%(prog)s list_cluster_node_pools --node 192.168.0.220 --node_id 51af01a0{ENDF}
    {LG}%(prog)s list_cluster_node_pools --node 192.168.0.220 --node_id 51af01a0 --json{ENDF}

{} {BOLD}Get cluster node pool details{END}.

    Show a pool ID, health and capacities for the specified cluster node and pool.
    Use --json to return an object with capacities in bytes.

    {LG}%(prog)s get_cluster_node_pool --node 192.168.0.220 --node_id 51af01a0 --pool Pool-0{ENDF}
    {LG}%(prog)s get_cluster_node_pool --node 192.168.0.220 --node_id 51af01a0 --pool Pool-0 --json{ENDF}

{} {BOLD}List cluster node Fibre Channel targets{END}.

    List Fibre Channel targets for a node ID reported by list_cluster_nodes.
    Use --json to return an array.

    {LG}%(prog)s list_cluster_node_fc_targets --node 192.168.0.220 --node_id 51af01a0{ENDF}
    {LG}%(prog)s list_cluster_node_fc_targets --node 192.168.0.220 --node_id 51af01a0 --json{ENDF}

{} {BOLD}Get cluster node Fibre Channel target{END}.

    Show details for the specified cluster node ID and Fibre Channel target WWN.
    Use --json to return an object.

    {LG}%(prog)s get_cluster_node_fc_target --node 192.168.0.220 --node_id 51af01a0 --wwn 21:00:00:00:00:00:00:01{ENDF}
    {LG}%(prog)s get_cluster_node_fc_target --node 192.168.0.220 --node_id 51af01a0 --wwn 21:00:00:00:00:00:00:01 --json{ENDF}

{} {BOLD}Get cluster node interface details{END}.

    Show details for the specified network interface on a cluster node.
    Use --json to return an object.

    {LG}%(prog)s get_cluster_node_interface --node 192.168.0.220 --node_id 51af01a0 --interface eth0{ENDF}
    {LG}%(prog)s get_cluster_node_interface --node 192.168.0.220 --node_id 51af01a0 --interface eth0 --json{ENDF}

{} {BOLD}Get cluster node status{END}.

    Show the cluster status and whether clustering is enabled for the selected node ID.
    Use --json to return an object.

    {LG}%(prog)s get_cluster_node_status --node 192.168.0.220 --node_id 51af01a0{ENDF}
    {LG}%(prog)s get_cluster_node_status --node 192.168.0.220 --node_id 51af01a0 --json{ENDF}

{} {BOLD}Get cluster ping node details{END}.

    Show the status of a monitored address on each cluster node.
    Use --json to return an object.

    {LG}%(prog)s get_cluster_ping_node --node 192.168.0.220 --address 192.0.2.10{ENDF}
    {LG}%(prog)s get_cluster_ping_node --node 192.168.0.220 --address 192.0.2.10 --json{ENDF}

{} {BOLD}Get cluster remote disk path{END}.

    Show the interfaces and status for a cluster remote disk path by ID.
    Use --json to return an object.

    {LG}%(prog)s get_cluster_remote_disk_path --node 192.168.0.220 --path_id 0{ENDF}
    {LG}%(prog)s get_cluster_remote_disk_path --node 192.168.0.220 --path_id 0 --json{ENDF}

{} {BOLD}Get cluster ring details{END}.

    Show the status and node interfaces for a cluster ring by ID.
    Use --json to return an object.

    {LG}%(prog)s get_cluster_ring --node 192.168.0.220 --ring_id 0{ENDF}
    {LG}%(prog)s get_cluster_ring --node 192.168.0.220 --ring_id 0 --json{ENDF}

{} {BOLD}Get cluster resource details{END}.

    Show the cluster resource for the specified pool, including its node, status and management state.
    Use --json to return an object.

    {LG}%(prog)s get_cluster_resource --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_cluster_resource --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool details{END}.

    Show the pool ID, health and capacities for a pool on the specified node.
    Use --json to return an object with capacities in bytes.

    {LG}%(prog)s get_pool --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}List pool disks{END}.

    List disks belonging to the specified pool on one node. Use --json to return an array.

    {LG}%(prog)s list_pool_disks --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s list_pool_disks --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool disk details{END}.

    Show details for a disk ID reported by list_pool_disks. Use --json to return an object.

    {LG}%(prog)s get_pool_disk --node 192.168.0.220 --pool Pool-0 --disk_id wwn-0x5000039fdadcc2f6{ENDF}
    {LG}%(prog)s get_pool_disk --node 192.168.0.220 --pool Pool-0 --disk_id wwn-0x5000039fdadcc2f6 --json{ENDF}

{} {BOLD}List pool vdevs{END}.

    List vdevs for the specified pool with their type, health and disk count.
    Use --json to return an array with disk details.

    {LG}%(prog)s list_pool_vdevs --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s list_pool_vdevs --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool vdev details{END}.

    Show details for a vdev name reported by list_pool_vdevs. Use --json to return an object.

    {LG}%(prog)s get_pool_vdev --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0{ENDF}
    {LG}%(prog)s get_pool_vdev --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0 --json{ENDF}

{} {BOLD}List pool vdev disks{END}.

    List disks for a vdev name reported by list_pool_vdevs. Use --json to return an array.

    {LG}%(prog)s list_pool_vdev_disks --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0{ENDF}
    {LG}%(prog)s list_pool_vdev_disks --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0 --json{ENDF}

{} {BOLD}Get pool vdev disk details{END}.

    Show details for a disk ID reported by list_pool_vdev_disks. Use --json to return an object.

    {LG}%(prog)s get_pool_vdev_disk --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0 --disk_id wwn-0x5000039fdadcc2f6{ENDF}
    {LG}%(prog)s get_pool_vdev_disk --node 192.168.0.220 --pool Pool-0 --vdev_name mirror-0 --disk_id wwn-0x5000039fdadcc2f6 --json{ENDF}

{} {BOLD}Get pool scrub status{END}.

    Show the current or last pool scan, including its type, state, progress and errors.
    Use --json to return an object.

    {LG}%(prog)s get_pool_scrub_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_scrub_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool scrub schedule{END}.

    List scheduled scrubs for the specified pool. Use --json to return an array.

    {LG}%(prog)s get_pool_scrub_schedule --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_scrub_schedule --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool TRIM status{END}.

    Show the pool autotrim setting and reported TRIM status and progress for its vdev disks.
    Use --json to return an object.

    {LG}%(prog)s get_pool_trim_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_trim_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool disk initialization status{END}.

    Show the reported initialization status and progress for the disks of a pool.
    Use --json to return an object.

    {LG}%(prog)s get_pool_initialize_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_initialize_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool resilver status{END}.

    Show the pool scan status when the node reports a resilver.
    With --json, scan is null if the node reports no resilver.

    {LG}%(prog)s get_pool_resilver_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_resilver_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool I/O statistics{END}.

    Show the pool I/O counters reported by JovianDSS. Use --json to return an object.

    {LG}%(prog)s get_pool_iostats --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_iostats --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool encryption status{END}.

    Show whether pool encryption is enabled and whether its password is configured.
    Use --json to return an object.

    {LG}%(prog)s get_pool_encryption_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_encryption_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool deduplication status{END}.

    Show the pool deduplication setting and ratio reported by JovianDSS.
    Use --json to return an object.

    {LG}%(prog)s get_pool_dedup_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_dedup_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool autoreplace status{END}.

    Show whether automatic disk replacement is enabled for the pool.
    Use --json to return an object.

    {LG}%(prog)s get_pool_autoreplace_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_autoreplace_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool import status{END}.

    Show the pool import result and individual import steps.
    Use --json to return an object.

    {LG}%(prog)s get_pool_import_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_import_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool special small blocks{END}.

    Show the special_small_blocks setting for the specified pool.
    Use --json to return an object.

    {LG}%(prog)s get_pool_special_small_blocks --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_special_small_blocks --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool system volume upgrade status{END}.

    Show the system volume upgrade status for the specified pool.
    Use --json to return an object.

    {LG}%(prog)s get_pool_sysvol_upgrade_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_sysvol_upgrade_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool licensed storage capacity{END}.

    Show the licensed storage capacity reported for the specified pool in bytes.
    Use --json to return an object.

    {LG}%(prog)s get_pool_license_storage_capacity --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_license_storage_capacity --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get current pool operation{END}.

    Show the current operation reported for the specified pool.
    Use --json to return an object.

    {LG}%(prog)s get_pool_operation --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_operation --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool status{END}.

    Show the pool health and status code reported by JovianDSS.
    Use --json to return an object.

    {LG}%(prog)s get_pool_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool health{END}.

    Show the health of the specified pool. Use --json to return an object.

    {LG}%(prog)s get_pool_health --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_health --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool size{END}.

    Show the total capacity of the specified pool in bytes. Use --json to return an object.

    {LG}%(prog)s get_pool_size --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_size --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get available pool capacity{END}.

    Show the available capacity of the specified pool in bytes. Use --json to return an object.

    {LG}%(prog)s get_pool_available --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_available --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get used pool capacity{END}.

    Show total capacity minus available capacity in bytes for the specified pool.
    Use --json to return an object.

    {LG}%(prog)s get_pool_used --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_used --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool usage percentage{END}.

    Show used capacity as a percentage of total pool capacity, rounded to two decimal places.
    With --json, usage_percent is null if the percentage cannot be calculated.

    {LG}%(prog)s get_pool_usage_percent --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_usage_percent --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get available pool capacity percentage{END}.

    Show available capacity as a percentage of total pool capacity, rounded to two decimal places.
    With --json, available_percent is null if the percentage cannot be calculated.

    {LG}%(prog)s get_pool_available_percent --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_available_percent --node 192.168.0.220 --pool Pool-0 --json{ENDF}

{} {BOLD}Get pool capacity{END}.

    Show total, used and available pool capacity in bytes, plus used and available percentages.
    Calculate used capacity as total minus available capacity and round percentages to two decimal places.
    Use --json to return an object.

    {LG}%(prog)s get_pool_capacity --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_capacity --node 192.168.0.220 --pool Pool-0 --json{ENDF}

    {LG}%(prog)s get_pool_fragmentation --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_fragmentation --node 192.168.0.220 --pool Pool-0 --json{ENDF}

    {LG}%(prog)s get_pool_expand_size --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_expand_size --node 192.168.0.220 --pool Pool-0 --json{ENDF}

    {LG}%(prog)s get_pool_autoexpand_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_autoexpand_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

    {LG}%(prog)s get_pool_failmode --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_failmode --node 192.168.0.220 --pool Pool-0 --json{ENDF}

    {LG}%(prog)s get_pool_readonly_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_readonly_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

    {LG}%(prog)s get_pool_multihost_status --node 192.168.0.220 --pool Pool-0{ENDF}
    {LG}%(prog)s get_pool_multihost_status --node 192.168.0.220 --pool Pool-0 --json{ENDF}

#######################################################################################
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

{BOLD}Get help:{END}

     {LG}%(prog)s -h{ENDF}

{BOLD}Get help for a single command:{END}

     {LG}%(prog)s create_factory_setup_files{ENDF}
     {LG}%(prog)s batch_setup{ENDF}
     {LG}%(prog)s create_pool{ENDF}
     {LG}...{ENDF}

{BOLD}Commands:{END}

{LG}{COMMANDS}{ENDF}
'''

    global parser
    global commands

    parser = argparse.ArgumentParser(
        prog='jdss-api-tools',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description='The %(prog)s remotely execute given command.'
    )
    commands = parser.add_argument(
        'cmd',
        metavar='command',
         choices =  'clone clone_existing_snapshot create_pool destroy_test_pool scrub set_scrub_scheduler create_storage_resource  \
                    modify_volume attach_volume_to_iscsi_target detach_volume_from_iscsi_target                                     \
                    detach_disk_from_pool remove_disk_from_pool add_read_cache_disk                                                 \
                    delete_clone delete_clones delete_snapshots delete_clone_existing_snapshot set_host set_time network            \
                    create_bond delete_bond bind_cluster disconnect_cluster add_ring set_ping_nodes set_mirror_path                 \
                    create_vip start_cluster stop_cluster move info download_settings                                               \
                    list_snapshots shutdown reboot batch_setup create_factory_setup_files activate import export cli initialize get_destination_flag set_destination_flag list_odp_tasks get_odp_task set_odp_task_state restart_odp_tasks create_volume disk_health list_disks download_logs list_iscsi_sessions create_odp_task modify_odp_task create_snapshot rollback_snapshot delete_volume restore_settings generate_readme delete_snapshot delete_odp_task list_volumes list_pools list_shares list_iscsi_targets list_iscsi_luns list_fc_targets list_fc_luns list_fc_groups list_fc_initiators list_iscsi_initiators list_iscsi_portals list_vips list_network_interfaces list_network_routes list_dns_servers get_default_gateway list_ntp_servers get_timezone get_system_time get_ntp_status get_hostname get_server_name get_server_description get_product_version get_serial_number get_license_status list_support_plans list_license_extensions get_license_agreement list_cluster_nodes list_cluster_resources get_cluster_status list_cluster_rings list_cluster_ping_nodes list_cluster_remote_disk_paths list_cluster_remote_disks list_cluster_local_disks list_cluster_shared_disks get_cluster_ping_nodes_policy get_cluster_node list_cluster_node_interfaces list_cluster_node_pools get_cluster_node_pool list_cluster_node_fc_targets get_cluster_node_fc_target get_cluster_node_interface get_cluster_node_status get_cluster_ping_node get_cluster_remote_disk_path get_cluster_ring get_cluster_resource get_pool list_pool_disks get_pool_disk list_pool_vdevs get_pool_vdev list_pool_vdev_disks get_pool_vdev_disk get_pool_scrub_status get_pool_scrub_schedule get_pool_trim_status get_pool_initialize_status get_pool_resilver_status get_pool_iostats get_pool_encryption_status get_pool_dedup_status get_pool_autoreplace_status get_pool_import_status get_pool_special_small_blocks get_pool_sysvol_upgrade_status get_pool_license_storage_capacity get_pool_operation get_pool_status get_pool_health get_pool_size get_pool_available get_pool_used get_pool_usage_percent get_pool_available_percent get_pool_capacity get_pool_fragmentation get_pool_expand_size get_pool_autoexpand_status get_pool_failmode get_pool_readonly_status get_pool_multihost_status'.split(),
        help='Commands:   %(choices)s.'
    )

    help_content     = get_args.__doc__
    help_items_count = help_content.count('{}')
    help_content     = help_content.replace('{}','{:2d}.')
    ## parser.epilog
    parser.epilog    = help_content.format(
        *range(1,help_items_count+1),                   ## auto numbering
        COMMANDS = nice_print(commands.choices),        ## commands set printed in columns
        BOLD     = Style.BRIGHT,
        END      = Style.NORMAL,                        ## END->End-Style
        LG       = Fore.LIGHTGREEN_EX,
        ENDF     = Fore.RESET                           ## ENDF->End-Foreground
    )

    parser.add_argument(
        '--nodes', '--node',
        metavar='ip-addr',
	#required=True,
        nargs='+',
        help='Enter nodes IP(s). Some commands work with multi nodes. Enter space separated IP or with .. range of IPs'
    )
    parser.add_argument(
        '--pool',
        metavar='name',
        nargs='+',
        help='Enter pool name'
    )
    parser.add_argument(
        '--volume',
        metavar='name',
        #default='auto',  #
        help='Enter required volume name. Default=auto, volume name will be auto-generated'
    )
    parser.add_argument(
        '--type',
        choices=['zvol', 'dataset'],
        help='Resource type for create_volume.'
    )
    parser.add_argument(
        '--disk_id',
        help='Disk ID from disk_health, list_pool_disks or list_pool_vdev_disks. Optional for disk_health.'
    )
    parser.add_argument(
        '--source',
        help='Source pool/resource for create_odp_task.'
    )
    parser.add_argument(
        '--destination',
        help='Destination pool/resource or IP:PORT/pool/resource for create_odp_task or modify_odp_task.'
    )
    parser.add_argument(
        '--retention',
        help='Source retention plan and default destination plan, for example "1day=>1hour".'
    )
    parser.add_argument(
        '--retention_dst',
        help='Destination retention plan for create_odp_task or modify_odp_task.'
    )
    parser.add_argument('--vdev_name', help='Vdev name from list_pool_vdevs for vdev detail and disk commands.')
    parser.add_argument('--ring_id', type=int, help='Cluster ring ID for get_cluster_ring.')
    parser.add_argument('--path_id', type=int, help='Remote disk path ID for get_cluster_remote_disk_path.')
    parser.add_argument('--address', help='Monitored IPv4 address for get_cluster_ping_node.')
    parser.add_argument('--interface', help='Interface name for get_cluster_node_interface.')
    parser.add_argument('--wwn', help='Fibre Channel target WWN for get_cluster_node_fc_target.')
    parser.add_argument('--node_id', help='Cluster node ID for cluster node status, detail, interface, pool and Fibre Channel target commands.')
    parser.add_argument(
        '--task_name',
        help='ODP task name as shown by list_odp_tasks (for example Pool-0/vol01).'
    )
    parser.add_argument(
        '--state',
        choices=['enable', 'disable'],
        help='Requested state for set_odp_task_state.'
    )
    parser.add_argument(
        '--all',
        dest='all_odp_tasks',
        action='store_true',
        help='Apply set_odp_task_state or restart_odp_tasks to every ODP task on the node.'
    )
    parser.add_argument(
        '--destination_flag',
        choices=['enable', 'disable'],
        help='Requested ODP destination flag state for set_destination_flag.'
    )
    parser.add_argument(
        '--storage_type',
        metavar='iscsi|smb|nfs|smb,nfs|fc',
        nargs='+',
        help='Enter iSCSI or FC(not implemented yet) or SMB or NFS or SMB,NFS'
    )
    parser.add_argument(
        '--size',
        metavar='size',
        default='1TB',
        help='Enter SAN (zvol) size in human readable format i.e. 100GB, 1TB, etc. Default=1TB'
    )
    parser.add_argument(
        '--new_size',
        metavar='new_size',
        help='Enter SAN (zvol) NEW bigger size in human readable format i.e. 100GB, 1TB, etc. Default=1TB'
    )
    parser.add_argument(
        '--blocksize',
        metavar='size',
        default='16KB',
        help='Enter SAN (zvol) blocksize: 4KB, 8KB, 16KB, 32KB, 64KB, 128KB, 256KB, 512KB, 1MB. Default=16KB'
    )
    parser.add_argument(
        '--recordsize',
        metavar='size',
        default='1MB',
        help='Enter NAS (vol) recordsize: 4KB, 8KB, 16KB, 32KB, 64KB, 128KB, 256KB, 512KB, 1MB. Default=1MB'
    )
    parser.add_argument(
        '--quota',
        metavar='quota',
        help='Enter NAS (vol) quota size in human readable format i.e. 100MB 100GB, 1TB, etc.'
    )
    parser.add_argument(
        '--reservation',
        metavar='reservation',
        help='Enter NAS (vol) reservation size in human readable format i.e. 100MB 100GB, 1TB, etc.'
    )
    parser.add_argument(
        '--provisioning',
        metavar='thin|thick',
        default='thin',
        help='Enter thin or thick provisioning option. Default=thin'
    )
    parser.add_argument(
        '--sync',
        metavar='always|standard|disabled',
        default='always',
        help='Enter write cache logging (sync): always, standard, disabled. Default=always'
    )
    parser.add_argument(
        '--logbias',
        metavar='latency|throughput',
        default='latency',
        help='Enter logbias. Default=latency'
    )
    parser.add_argument(
        '--primarycache',
        metavar='all|none|metadata',
        default='all',
        help='Enter primarycache: all, none, metadata. Default=all'
    )
    parser.add_argument(
        '--secondarycache',
        metavar='all|none|metadata',
        default='all',
        help='Enter secondarycache: all, none, metadata. Default=all'
    )
    parser.add_argument(
        '--compression',
        metavar='off|lz4|lzjb|zle|gzip|gzip-1|gzip-2|gzip-3|gzip-4|gzip-5|gzip-6|gzip-7|gzip-8|gzip-9',
        default='lz4',
        help='Enter compression type or disable with "off"'
    )
    parser.add_argument(
        '--dedup',
        metavar='off|on|verify|sha256|sha256|verify',
        default='off',
        help='Enter dedup type or disable with "off"'
    )
    parser.add_argument(
        '--target',
        metavar='name',
        help='iSCSI target name. Optional filter for list_iscsi_sessions. Auto-generated when creating a target if omitted.'
    )
    parser.add_argument(
        '--quantity',
        metavar='number',
        default=1,
        type=int,
        help='Enter number of storage resources to create. Default=1'
    )
    parser.add_argument(
        '--start_with',
        metavar='number',
        default=0,
        type=int,
        help='Enter starting number of the consecutive number. Default=0'
    )
    parser.add_argument(
        '--zvols_per_target',
        metavar='number',
        default=1,
        type=int,
        help='Enter number of zvols to be attached to a single target. Default=1'
    )
    parser.add_argument(
        '--increment',
        metavar='number',
        choices=increment_options,
        default=100,
        type=int,
        help='Enter the target auto-numbering incremental. Default=100'
    )
    parser.add_argument(
        '--cluster',
        metavar='name',
        help='Enter the cluster name'
    )
    parser.add_argument(
        '--confirm',
        action='store_true',
        help='Confirm a delete, restore, or rollback command that requires explicit confirmation.'
    )
    parser.add_argument(
        '--preview',
        action='store_true',
        help='Preview the impact of rollback_snapshot without changing the resource.'
    )
    parser.add_argument(
        '--snapshot',
        metavar='name',
        help='Enter snapshot name'
    )
    parser.add_argument(
        '--jbods',
        metavar='number',
        default=1,
        type=int,
        help='Enter number of JBODs. Default=1'
    )
    parser.add_argument(
        '--jbod_disks',
        metavar='number',
        default=1,
        type=int,
        help='Enter number of disks in JBOD'
    )
    parser.add_argument(
        '--vdev_disks',
        metavar='number',
        default=1,
        type=int,
        help='Enter number of disks in vdev'
    )
    parser.add_argument(
        '--vdev',
        metavar='type',
        default='single',
        help='Enter vdev type: single, mirror, raidz1, raidz2, raid3'
    )
    parser.add_argument(
        '--vdevs',
        metavar='number',
        default=1,
        type=int,
        help='Enter number of vdevs in pool'
    )
    parser.add_argument(
        '--disk_wwn',
        metavar='wwn',
        default=None,
        help='Enter disk wwn, i.e.: wwn-0x5000c5008574a736'
    )
    parser.add_argument(
        '--host',
        metavar='name',
        default=None,
        help='Enter host name'
    )
    parser.add_argument(
        '--server',
        metavar='name',
        default=None,
        help='Enter server name'
    )
    parser.add_argument(
        '--description',
        metavar='desc.',
        default=None,
        help='Enter server description'
    )
    parser.add_argument(
        '--timezone',
        metavar='zone',
        default=None,
        help='Enter timezone'
    )
    parser.add_argument(
        '--ntp',
        metavar='ON|OFF',
        default='ON',
        help='Enter "ON" to enable, "OFF" to disable NTP'
    )
    parser.add_argument(
        '--ntp_servers',
        metavar='servers',
        nargs='+',
        default=['0.pool.ntp.org','1.pool.ntp.org','2.pool.ntp.org'],
        help='Enter NTP servers(s)'
    )
    parser.add_argument(
        '--nic',
        metavar='name',
        default=None,
        help='Enter NIC name. Example: eth0, eth1, bond0, bond1, etc.'
    )
    parser.add_argument(
        '--new_ip',
        metavar='address',
        default=None,
        help='Enter new IP address for selected NIC'
    )
    parser.add_argument(
        '--new_mask',
        metavar='mask',
        default='255.255.255.0',
        help='Enter new subnet mask for selected NIC'
    )
    parser.add_argument(
        '--new_gw',
        metavar='address',
        default=None,
        help='Enter new gateway for selected NIC'
    )
    parser.add_argument(
        '--new_dns',
        metavar='address',
        nargs='+',
        default=None,   ## default None, empty string "" will clear DNS
        help='Enter new DNS address or space separated list'
    )
    parser.add_argument(
        '--bond_type',
        metavar='type',
        choices=['active-backup', 'balance-rr'],
        default='active-backup',
        help='Enter bond type (balance-rr, active-backup). Default=active-backup'
    )
    parser.add_argument(
        '--bond_nics',
        metavar='nics',
        nargs='+',
        help='Enter at least two NICs names, space separated bond NICs'
    )
    parser.add_argument(
        '--mirror_nics',
        metavar='nics',
        nargs='+',
        default=None,
        help='Enter space separated mirror path NICs'
    )
    parser.add_argument(
        '--ring_nics',
        metavar='nics',
        nargs='+',
        default=None,
        help='Enter space separated ring NICs'
    )
    parser.add_argument(
        '--vip_name',
        metavar='name',
        default=None,
        help='Enter new VIP name (alias)'
    )
    parser.add_argument(
        '--ping_nodes',
        metavar='ip-addr',
        nargs='+',
        help='Enter ping nodes IPs. Enter at least 2 space separated IPs'
    )
    parser.add_argument(
        '--vip_nics',
        metavar='nics',
        nargs='+',
        default=None,
        help='Enter space separated NICs of both cluster nodes, or single NIC for single node'
    )
    parser.add_argument(
        '--vip_ip',
        metavar='address',
        default=None,
        help='Enter new VIP address'
    )
    parser.add_argument(
        '--vip_mask',
        metavar='mask',
        default='255.255.255.0',
        help='Enter VIP subnet mask'
    )
    parser.add_argument(
        '--user',
        metavar='user',
        default='admin',
        help='RESTapi user. Default=admin'
    )
    parser.add_argument(
        '--pswd',
        metavar='password',
        default='admin',
        help='Administrator password. Default=admin'
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Print one JSON document to stdout for supported read commands, with diagnostics on stderr.'
    )
    parser.add_argument(
        '--ca_cert',
        metavar='FILE.pem',
        help='Verify REST API TLS using this PEM CA bundle. If omitted, certificate verification is disabled.'
    )
    parser.add_argument(
        '--api_version',
        choices=['auto', 'v3', 'v4'],
        default='auto',
        help='REST API version. Auto prefers v4 and falls back to v3 for compatible operations.'
    )
    parser.add_argument(
        '--port',
        metavar='port',
        default=82,
        type=int,
        help='RESTapi port. Default=82'
    )
    parser.add_argument(
        '--delay',
        metavar='seconds',
        default=30,
        type=int,
        help='User defined reboot/shutdown or move delay. Default=30 sec'
    )
    parser.add_argument(
        '--disk_size_range',
        metavar='size',
        nargs='+',
        help='Enter disk size range in human readable format i.e. 100GB, 1TB'
    )
    parser.add_argument(
        '--tolerance',
        metavar='tolerance',
        default='5GB',
        help='Disk size tolerance in human readable format i.e. 50GB. Treat smaller disks still as equal in size. Default=5GB'
    )
    parser.add_argument(
        '--share_name',
        metavar='name',
        default='auto',
        help='Enter share name. Default for clone actions=auto_api_backup_share. Default for creating NAS-resource=auto'
    )
    parser.add_argument(
        '--visible',
        dest='visible',
        action='store_true',
        default=False,
        help='SMB share is created as invisible by default'
    )
    parser.add_argument(
        '--bind_node_password',
        metavar='password',
        default='admin',
        help='Bind node password. Default=admin'
    )
    parser.add_argument(
        '--scrub_action',
        metavar='start|stop|status',
        choices=['start', 'stop', 'status'],
        default='start',
        help='Enter scrub action. Default=start'
    )
    parser.add_argument(
        '--initialize_action',
        metavar='start|cancel|suspend',
        choices=['start', 'cancel', 'suspend'],
        default='start',
        help='Enter initialize action. Default=start'
    )
    parser.add_argument(
        '--day_of_the_month',
        metavar='day',
        nargs = '*',
        choices=[str(i) for i in range(1,32)],
        help='Enter the day of a month of schedule plan. Default=1'
    )
    parser.add_argument(
        '--month_of_the_year',
        metavar='day',
        nargs = '*',
        choices=[str(i) for i in range(1,13)],
        help='Enter the month or months (space separated) of the year of schedule plan. Default=1 2 3 4 5 6 7 8 9 10 11 12 (every month)'
    )
    parser.add_argument(
        '--day_of_the_week',
        metavar='day',
        nargs = '*',
        choices=[str(i) for i in range(1,8)],
        help='Enter the day or days (space separated) of the week of schedule plan'
    )
    parser.add_argument(
        '--hour',
        metavar='hour',
        nargs = '*',
        choices=[str(i) for i in range(24)],
        help='Enter the hour of schedule plan. Default=0'
    )
    parser.add_argument(
        '--minute',
        metavar='minute',
        nargs = '*',
        choices=[str(i) for i in range(60)],
        help='Enter the minute of schedule plan. Default=15'
    )
    parser.add_argument(
        '--older_than',
        metavar='age_string',
        nargs = '*',
        default=['99years'],
        help='The older_than option is human readable clone age. Units: year(s),y   month(s),m   week(s),w   day(s),d   hour(s),h   minute(s),min   second(s),sec'
    )
    parser.add_argument(
        '--menu',
        dest='menu',
        action='store_true',
        default=False,
        help='Interactive menu. Auto-start with --jbods_num > 1'
    )
    parser.add_argument(
        '--setup_files',
        metavar='file',
        nargs='+',
        type=argparse.FileType('r')
    )
    parser.add_argument(
        '--all_snapshots',
        dest='all_snapshots',
        action='store_true',
        default=False,
        help='This option will list all snapshots, otherwise the info command will show most recent snapshot only'
    )
    parser.add_argument(
        '--all_dataset_snapshots',
        dest='all_dataset_snapshots',
        action='store_true',
        default=False,
        help='This option will list all dataset snapshots (skipping zvol snapshots), otherwise the info command will show most recent snapshot for both datasets and zvols only'
    )
    parser.add_argument(
        '--all_zvol_snapshots',
        dest='all_zvol_snapshots',
        action='store_true',
        default=False,
        help='This option will list all zvol snapshots (skipping dataset snapshots), otherwise the info command will show most recent snapshot for both datasets and zvols only'
    )
    parser.add_argument(
        '--online',
        dest='online',
        action='store_true',
        default=False,
        help='Send Online Product Activation request. It requires an internet connection'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        default=False,
        help='Force action'
    )
    parser.add_argument(
        '--directory',
        metavar='directory',
        default='',
        help='Directory for downloaded settings, logs, or generated README. Required for generate_readme.'
    )
    parser.add_argument(
        '--settings_file',
        metavar='FILE.cnf',
        help='Local configuration backup for restore_settings.'
    )
    parser.add_argument(
        '--scope',
        choices=['system', 'storage', 'both'],
        help='Configuration to apply with restore_settings.'
    )
    parser.add_argument(
        '--keep_settings',
        action='store_true',
        default=False,
        help='Keep just generated and downloaded settings in the system'
    )
    parser.add_argument(
        '--recovery_import',
        dest='recovery_import',
        action='store_true',
        default=False,
        help='Forced import of pool in recovery mode. It must be used for a non-importable pool'
    )
    parser.add_argument(
        '--ignore_missing_write_log',
        dest='ignore_missing_write_log',
        action='store_true',
        default=False,
        help='Forced import of pool with missing write-log device'
    )
    parser.add_argument(
        '--ignore_unfinished_resilver',
        dest='ignore_unfinished_resilver',
        action='store_true',
        default=False,
        help='Forced import of pool with unfinished resilver'
    )
    parser.add_argument(
        '--enable',
        dest='enabled',
        action='store_true',
        default=False,
        help='To enable a function'
    )
    parser.add_argument(
        '--disable',
        dest='enabled',
        action='store_false',
        default=False,
        help='To disable a function'
    )

    test_mode = False

    ## TESTING ONLY!
    #test_mode = True
    #test_command_line = 'activate --online --node 192.168.0.82'
    #test_command_line = 'modify_volume --pool Pool-0 --volume zvol --new_size 11060GB --node 192.168.0.42'
    #test_command_line = 'network --nic bond0 --new_ip 192.168.0.85 --node 192.168.0.82'
    #test_command_line = 'set_ping_nodes --ping_nodes 192.168.0.30 192.168.0.40 --node 192.168.0.82'
    #test_command_line = 'set_scrub_scheduler --pool Pool-PROD --node 192.168.0.82'
    #test_command_line = 'set_scrub_scheduler --node 192.168.0.82'
    #test_command_line = 'bind_cluster --node 192.168.0.82 192.168.0.83'
    #test_command_line = 'disconnect_cluster --node 192.168.0.80 192.168.0.81'
    #test_command_line = 'add_ring --ring_nics eth4 eth4 --node 192.168.0.82'
    #test_command_line = 'delete_snapshots --pool Pool-NEW --volume vol00 --older_than 30min --delay 1 --node 192.168.0.32'
    #test_command_line = 'reboot --force --delay 0 --node 192.168.0.42'
    #test_command_line = 'delete_bond --nic bond0 --node 192.168.0.82'
    #test_command_line = 'create_bond --bond_nics eth2 eth3 --bond_type active-backup --new_ip 192.168.33.82 --node 192.168.0.82'
    #test_command_line = 'move --pool Pool-0 --delay 0 --node 192.168.0.82'
    #test_command_line = 'clone --pool Pool-0 --volume zvol00 --primarycache none --secondarycache none --node 192.168.0.82'
    #test_command_line = 'delete_snapshots --pool Pool-0 --volume zvol100 --older_than 20min --delay 10 --node 192.168.0.80'
    #test_command_line = 'set_mirror_path --mirror_nics bond1 bond1 --node 192.168.0.80'
    #test_command_line = 'detach_disk_from_pool --pool Pool-0 --disk_wwn wwn-0x500003948833b740 --node 192.168.0.80'
    #test_command_line = 'remove_disk_from_pool --pool Pool-TEST --disk_wwn wwn-0x500003948833b688 --node 192.168.0.32'
    #test_command_line = 'add_read_cache_disk --pool Pool-TEST --disk_wwn wwn-0x500003948833b688 --node 192.168.0.32'
    #test_command_line = 'create_storage_resource --pool Pool-0 --storage_type iscsi --node 192.168.0.80'
    #test_command_line = 'start_cluster --node 192.168.0.80'
    #test_command_line = 'stop_cluster --node 192.168.0.80'
    #test_command_line = 'info --node 192.168.0.82'
    #test_command_line = 'initialize --initialize_action start --node 192.168.0.82'
    #test_command_line = 'initialize --initialize_action cancel --node 192.168.0.82'
    #test_command_line = 'cli --enable --node 192.168.0.82'
    #test_command_line = 'cli --disable --node 192.168.0.82'
    #test_command_line = 'download_settings --directory C:\cli --nodes 192.168.0.32 192.168.0.42'
    #test_command_line = 'info --pool Pool-0 --volume zvol00 --node 192.168.0.82'
    #test_command_line = 'clone --pool Pool-TEST --volume vol00 --node 192.168.0.82'
    #test_command_line = 'create_storage_resource --pool Pool-0 --storage_type iscsi --volume TEST-0309-1100 --target iqn.2019-09:zfs-odps-backup01.disaster-recovery --node 192.168.0.32'
    #test_command_line = 'create_vip --pool Pool-0 --vip_name vip21 --vip_ip 192.168.21.100 --vip_nics eth2 eth2 --node 192.168.0.80'
    #test_command_line = 'delete_clones --pool Pool-0 --volume zvol100 --older_than 15_sec --delay 1 --node 192.168.0.32'
    #test_command_line = 'import --node 192.168.0.32'
    #test_command_line = 'create_pool --pool Pool-PROD --vdev mirror --vdevs 1 --vdev_disks 4 --node 192.168.0.82'
    #test_command_line = 'destroy_test_pool --pool Pool-TEST --node 192.168.0.82'
    #test_command_line = 'create_pool --pool Pool-PROD --vdev raidz2 --vdevs 2 --vdev_disks 4 --disk_size_range 20GB 20GB --node 192.168.0.82'
    #test_command_line = 'create_pool --pool Pool-TEST --vdev raidz2 --vdevs 3 --vdev_disks 4 --node 192.168.0.82'
    #test_command_line = 'create_storage_resource --pool Pool-0 --storage_type iscsi --volume TEST01 --quantity 3 --node 192.168.0.80'
    #test_command_line = 'create_storage_resource --pool Pool-0 --storage_type iscsi --target testme --quantity 3 --node 192.168.0.80'
    #test_command_line = 'create_storage_resource --pool Pool-0 --storage_type smb --share_name testshare --quantity 3 --node 192.168.0.80'
    #test_command_line = 'create_storage_resource --pool Pool-0 --storage_type iscsi --quantity 3 --start_with 223 --zvols_per_target 4 --node 192.168.0.80'


    ## ARGS
    if test_mode:
        argv = test_command_line.split()
    elif batch_args_line:
        argv = batch_args_line.split()
    else:
        argv = sys.argv[1:]
    args = parser.parse_args(argv)
    if argv == [args.cmd]:
        print_help_item(args.cmd)
        parser.exit(1)
    ## convert args Namespace to dictionary
    args = vars(args)
    ## '' in command line is validated as "''"
    ## need to replace it with empty string
    for key,value in args.items():
        if type(value) is str:
            if value in "''":
                args[key] = ""

    global api_port, api_user, api_password, action, pool_name, pools_names, volume_name
    global preferred_api_version, ca_cert, json_output, rollback_confirmed
    global storage_type, storage_volume_type, size, new_size, blocksize, recordsize, quota
    global reservation, sync, logbias, sparse, primarycache, secondarycache, compression, dedup
    global snapshot_name, properties, nodes, ping_nodes, node, delay, menu, older_than
    global share_name, visible, jbod_disks_num, vdev_disks_num, jbods_num, vdevs_num, vdev_type
    global disk_size_tolerance, disk_size_range, number_of_disks_in_jbod, disk_wwn
    global nic_name, new_ip_addr, new_mask, new_gw, new_dns, bond_type, bond_nics, mirror_nics
    global disk_id, pool_vdev_name
    global ring_nics, host_name, server_name, server_description, timezone, ntp, ntp_servers
    global vip_name, vip_nics, vip_ip, vip_mask, bind_node_password
    global pool_based_consecutive_number_generator
    #global cluster_pool_names
    global target_name, cluster_name, quantity, start_with, zvols_per_target, increment
    global scrub_action, initialize_action, destination_flag, task_name, odp_task_state, all_odp_tasks
    global cluster_node_id, fc_target_wwn, cluster_interface, cluster_ping_address, cluster_path_id, cluster_ring_id
    global odp_source, odp_destination, odp_retention, odp_retention_dst
    global day_of_the_month, month_of_the_year, day_of_the_week, hour, minute, setup_files
    global all_snapshots, all_dataset_snapshots, all_zvol_snapshots, online
    global force, recovery_import, ignore_missing_write_log, ignore_unfinished_resilver
    global to_print_timestamp_msg, keep_settings, directory, enabled
    global settings_file, settings_scope

    json_output = args['json']
    rollback_confirmed = args['confirm'] and args['cmd'] == 'rollback_snapshot'
    if json_output and (args['cmd'] not in JSON_READ_COMMANDS or batch_args_line):
        parser.error('--json is available for standalone read commands: ' + ', '.join(JSON_READ_COMMANDS))

    if args['cmd'] == 'generate_readme':
        action = args['cmd']
        directory = args['directory']
        if not directory:
            parser.error('generate_readme requires --directory')
        return

    ca_cert = args['ca_cert']
    if ca_cert is not None:
        if not ca_cert.strip():
            parser.error('--ca_cert requires a PEM CA bundle path')
        ca_cert = os.path.abspath(ca_cert)
        try:
            ssl.create_default_context(cafile=ca_cert)
        except (OSError, ValueError) as exc:
            parser.error(f'cannot load TLS CA bundle {ca_cert}: {exc}')

    preferred_api_version       = args['api_version']
    api_port                    = args['port']
    api_user                    = args['user']
    api_password                = args['pswd']
    action                      = args['cmd']				## the command
    pool_name                   = args['pool']
    volume_name                 = args['volume']
    destination_flag            = args['destination_flag']
    task_name                   = args['task_name']
    cluster_ring_id = args['ring_id']
    if action == 'get_cluster_ring':
        if cluster_ring_id is None or cluster_ring_id < 0:
            parser.error('get_cluster_ring requires a non-negative --ring_id')
    elif cluster_ring_id is not None:
        parser.error('--ring_id is only supported by get_cluster_ring')

    cluster_path_id = args['path_id']
    if action == 'get_cluster_remote_disk_path':
        if cluster_path_id is None or cluster_path_id < 0:
            parser.error('get_cluster_remote_disk_path requires a non-negative --path_id')
    elif cluster_path_id is not None:
        parser.error('--path_id is only supported by get_cluster_remote_disk_path')

    cluster_ping_address = args['address']
    if action == 'get_cluster_ping_node':
        if not cluster_ping_address or not valid_ip(cluster_ping_address):
            parser.error('get_cluster_ping_node requires a valid IPv4 --address')
    elif cluster_ping_address is not None:
        parser.error('--address is only supported by get_cluster_ping_node')

    cluster_node_id = args['node_id']
    cluster_interface = args['interface']
    if action == 'get_cluster_node_interface':
        if not cluster_interface or not re.fullmatch(r'[A-Za-z0-9_.:-]+', cluster_interface) or cluster_interface in ('.', '..'):
            parser.error('get_cluster_node_interface requires a valid --interface')
    elif cluster_interface is not None:
        parser.error('--interface is only supported by get_cluster_node_interface')
    fc_target_wwn = args['wwn']
    if action == 'get_cluster_node_fc_target':
        if not fc_target_wwn or not re.fullmatch(r'(?:[0-9A-Fa-f]{2}:){7}[0-9A-Fa-f]{2}', fc_target_wwn):
            parser.error('get_cluster_node_fc_target requires a valid --wwn (eight colon-separated hex bytes)')
        if not re.fullmatch(r'[0-9A-Fa-f]{8}', cluster_node_id or ''):
            parser.error('get_cluster_node_fc_target requires a valid --node_id (eight hexadecimal digits)')
        fc_target_wwn = fc_target_wwn.lower()
    elif fc_target_wwn is not None:
        parser.error('--wwn is only supported by get_cluster_node_fc_target')
    if action in ('get_cluster_node_pool', 'get_cluster_resource', 'get_pool', 'list_pool_disks', 'get_pool_disk', 'list_pool_vdevs', 'get_pool_vdev', 'list_pool_vdev_disks', 'get_pool_vdev_disk', 'get_pool_scrub_status', 'get_pool_scrub_schedule', 'get_pool_trim_status', 'get_pool_initialize_status', 'get_pool_resilver_status', 'get_pool_iostats', 'get_pool_encryption_status', 'get_pool_dedup_status', 'get_pool_autoreplace_status', 'get_pool_import_status', 'get_pool_special_small_blocks', 'get_pool_sysvol_upgrade_status', 'get_pool_license_storage_capacity', 'get_pool_operation', 'get_pool_status', 'get_pool_health', 'get_pool_size', 'get_pool_available', 'get_pool_used', 'get_pool_usage_percent', 'get_pool_available_percent', 'get_pool_capacity', 'get_pool_fragmentation', 'get_pool_expand_size', 'get_pool_autoexpand_status', 'get_pool_failmode', 'get_pool_readonly_status', 'get_pool_multihost_status') and (
            not pool_name or len(pool_name) != 1 or not pool_name[0].strip() or pool_name[0] in ('.', '..')):
        parser.error(f'{action} requires one valid --pool')
    if action in ('get_cluster_node', 'list_cluster_node_interfaces', 'list_cluster_node_pools', 'get_cluster_node_pool', 'list_cluster_node_fc_targets', 'get_cluster_node_fc_target', 'get_cluster_node_interface', 'get_cluster_node_status'):
        if not cluster_node_id or not re.fullmatch(r'[A-Za-z0-9_-]+', cluster_node_id):
            parser.error(f'{action} requires a valid --node_id')
    elif cluster_node_id is not None:
        parser.error('--node_id is only supported by cluster node status, detail, interface, pool and Fibre Channel target commands')

    odp_task_state              = args['state']
    all_odp_tasks               = args['all_odp_tasks']

    if action == 'set_odp_task_state':
        if odp_task_state is None:
            parser.error('set_odp_task_state requires --state')
        if (task_name is not None) == all_odp_tasks or (task_name is not None and not task_name.strip()):
            parser.error('set_odp_task_state requires exactly one of --task_name or --all')
    elif action == 'restart_odp_tasks':
        if not all_odp_tasks:
            parser.error('restart_odp_tasks requires --all')
        if odp_task_state is not None:
            parser.error('--state is only supported by set_odp_task_state')
    elif odp_task_state is not None or all_odp_tasks:
        parser.error('--state is for set_odp_task_state; --all is for set_odp_task_state and restart_odp_tasks')

    if action in ('get_odp_task', 'modify_odp_task', 'delete_odp_task') and not (task_name and task_name.strip()):
        parser.error(f'{action} requires --task_name')
    if action not in ('get_odp_task', 'modify_odp_task', 'delete_odp_task', 'set_odp_task_state') and task_name is not None:
        parser.error('--task_name is only supported by get_odp_task, modify_odp_task, delete_odp_task and set_odp_task_state')
    if action in ('list_odp_tasks', 'get_odp_task', 'modify_odp_task', 'delete_odp_task', 'set_odp_task_state', 'restart_odp_tasks') and not args['nodes']:
        parser.error(f'{action} requires one --node')

    odp_source = args['source']
    odp_destination = args['destination']
    odp_retention = args['retention']
    odp_retention_dst = args['retention_dst']
    if action == 'create_odp_task':
        if not args['nodes'] or not all(value and value.strip() for value in (odp_source, odp_destination, odp_retention)):
            parser.error('create_odp_task requires --node, --source, --destination and --retention')
        if odp_source == odp_destination:
            parser.error('--source and --destination must identify different resources')
        if odp_retention_dst is None:
            odp_retention_dst = odp_retention
        elif not odp_retention_dst.strip():
            parser.error('--retention_dst must be a nonempty retention plan')
    elif action == 'modify_odp_task':
        if odp_source is not None:
            parser.error('modify_odp_task identifies the source with --task_name')
        if odp_retention is None and odp_retention_dst is None:
            parser.error('modify_odp_task requires --retention or --retention_dst')
        if any(value is not None and not value.strip() for value in (odp_retention, odp_retention_dst, odp_destination)):
            parser.error('--retention, --retention_dst and --destination must be nonempty when specified')
        if odp_destination is not None and odp_retention_dst is None:
            parser.error('--destination requires --retention_dst for modify_odp_task')
    elif any(value is not None for value in (odp_source, odp_destination, odp_retention, odp_retention_dst)):
        parser.error('ODP retention and destination options are only supported by create_odp_task and modify_odp_task')

    pool_vdev_name = args['vdev_name']
    if action in ('get_pool_vdev', 'list_pool_vdev_disks', 'get_pool_vdev_disk'):
        if not pool_vdev_name or not pool_vdev_name.strip() or pool_vdev_name in ('.', '..'):
            parser.error(f'{action} requires a valid --vdev_name')
    elif pool_vdev_name is not None:
        parser.error('--vdev_name is only supported by get_pool_vdev, list_pool_vdev_disks and get_pool_vdev_disk')

    disk_id = args['disk_id']
    if action in ('disk_health', 'list_disks', 'download_logs') and not args['nodes']:
        parser.error(f'{action} requires one --node')
    if action == 'disk_health':
        if disk_id is not None and not disk_id.strip():
            parser.error('--disk_id must be a nonempty disk ID')
    elif action in ('get_pool_disk', 'get_pool_vdev_disk'):
        if not disk_id or not disk_id.strip() or disk_id in ('.', '..'):
            parser.error(f'{action} requires a valid --disk_id')
    elif disk_id is not None:
        parser.error('--disk_id is only supported by disk_health, get_pool_disk and get_pool_vdev_disk')

    if action == 'delete_volume':
        if not (pool_name and len(pool_name) == 1 and volume_name and volume_name.strip() and args['nodes']):
            parser.error('delete_volume requires one --node, one --pool and --volume')
        if not args['confirm']:
            parser.error('delete_volume requires --confirm')
    elif action == 'restore_settings':
        if not (args['nodes'] and args['settings_file'] and args['scope']):
            parser.error('restore_settings requires one --node, --settings_file and --scope')
        if not args['confirm']:
            parser.error('restore_settings requires --confirm')
    elif action == 'delete_odp_task':
        if not args['confirm']:
            parser.error('delete_odp_task requires --confirm')
    elif args['confirm'] and action not in ('rollback_snapshot', 'delete_snapshot'):
        parser.error('--confirm is only supported by delete_volume, delete_snapshot, delete_odp_task, restore_settings and rollback_snapshot')
    settings_file = args['settings_file']
    settings_scope = args['scope']
    if action != 'restore_settings' and (settings_file is not None or settings_scope is not None):
        parser.error('--settings_file and --scope are only supported by restore_settings')

    if action in ('create_snapshot', 'rollback_snapshot', 'delete_snapshot'):
        snapshot = args['snapshot']
        if not (pool_name and len(pool_name) == 1 and volume_name and volume_name.strip()
                and snapshot and snapshot.strip() and args['nodes']):
            parser.error(f'{action} requires one --node, one --pool, --volume and --snapshot')
    if action == 'delete_snapshot' and not args['confirm']:
        parser.error('delete_snapshot requires --confirm')
    if action == 'rollback_snapshot':
        if args['preview'] == args['confirm']:
            parser.error('rollback_snapshot requires exactly one of --preview or --confirm')
        if json_output and args['confirm']:
            parser.error('--json is only supported with --preview for rollback_snapshot')
    if action != 'rollback_snapshot' and args['preview']:
        parser.error('--preview is only supported by rollback_snapshot')

    if action in ('list_pools', 'list_iscsi_targets', 'list_iscsi_luns', 'list_fc_targets', 'list_fc_luns', 'list_fc_groups', 'list_fc_initiators', 'list_iscsi_initiators', 'list_iscsi_portals', 'list_vips', 'list_network_interfaces', 'list_network_routes', 'list_dns_servers', 'get_default_gateway', 'list_ntp_servers', 'get_timezone', 'get_system_time', 'get_ntp_status', 'get_hostname', 'get_server_name', 'get_server_description', 'get_product_version', 'get_serial_number', 'get_license_status', 'list_support_plans', 'list_license_extensions', 'get_license_agreement', 'list_cluster_nodes', 'list_cluster_resources', 'get_cluster_status', 'list_cluster_rings', 'list_cluster_ping_nodes', 'list_cluster_remote_disk_paths', 'list_cluster_remote_disks', 'list_cluster_local_disks', 'list_cluster_shared_disks', 'get_cluster_ping_nodes_policy', 'get_cluster_node', 'list_cluster_node_interfaces', 'list_cluster_node_pools', 'get_cluster_node_pool', 'list_cluster_node_fc_targets', 'get_cluster_node_fc_target', 'get_cluster_node_interface', 'get_cluster_node_status', 'get_cluster_ping_node', 'get_cluster_remote_disk_path', 'get_cluster_ring', 'get_cluster_resource', 'get_pool', 'list_pool_disks', 'get_pool_disk', 'list_pool_vdevs', 'get_pool_vdev', 'list_pool_vdev_disks', 'get_pool_vdev_disk', 'get_pool_scrub_status', 'get_pool_scrub_schedule', 'get_pool_trim_status', 'get_pool_initialize_status', 'get_pool_resilver_status', 'get_pool_iostats', 'get_pool_encryption_status', 'get_pool_dedup_status', 'get_pool_autoreplace_status', 'get_pool_import_status', 'get_pool_special_small_blocks', 'get_pool_sysvol_upgrade_status', 'get_pool_license_storage_capacity', 'get_pool_operation', 'get_pool_status', 'get_pool_health', 'get_pool_size', 'get_pool_available', 'get_pool_used', 'get_pool_usage_percent', 'get_pool_available_percent', 'get_pool_capacity', 'get_pool_fragmentation', 'get_pool_expand_size', 'get_pool_autoexpand_status', 'get_pool_failmode', 'get_pool_readonly_status', 'get_pool_multihost_status') and not args['nodes']:
        parser.error(f'{action} requires one --node')

    if action in ('list_volumes', 'list_shares') and not (pool_name and len(pool_name) == 1 and args['nodes']):
        parser.error(f'{action} requires one --pool and one --node')

    if action == 'list_iscsi_sessions':
        if not (pool_name and len(pool_name) == 1 and args['nodes']):
            parser.error('list_iscsi_sessions requires one --pool and one --node')
        if args['target'] is not None and not args['target'].strip():
            parser.error('--target must be a nonempty iSCSI target name')

    volume_type = args['type']
    if action == 'create_volume':
        if not (volume_type and pool_name and len(pool_name) == 1 and volume_name and volume_name.strip() and args['nodes']):
            parser.error('create_volume requires --type, one --pool, --volume and one --node')
        if args['storage_type'] is not None:
            parser.error('create_volume uses --type instead of --storage_type')
        storage_volume_type = 'volume' if volume_type == 'zvol' else 'dataset'
    elif volume_type is not None:
        parser.error('--type is only supported by create_volume')

    if action in ('get_destination_flag', 'set_destination_flag'):
        if not pool_name or len(pool_name) != 1 or not volume_name:
            sys_exit_with_timestamp(f'Error: {action} expects one --pool and one --volume')
        if (action == 'set_destination_flag') != (destination_flag is not None):
            sys_exit_with_timestamp('Error: --destination_flag is required for set_destination_flag only')

                                ## set default to auto except 'delete_clones', 'delete_snapshots'
    volume_name                 = volume_name if volume_name or action in ('delete_clones','delete_snapshots') else 'auto' 
    storage_type                = args['storage_type']			## it will be converted to upper below

    sparse                      = args['provisioning'].upper()	        ## THICK | THIN, default==THIN
    sparse                      = True if sparse in 'THIN' else False

    size                        = args['size']
    size                        = human_to_bytes(size)

    new_size                    = args['new_size']
    new_size                    = human_to_bytes(new_size)

    blocksize                   = args['blocksize']
    blocksize                   = human_to_bytes(blocksize)

    recordsize                  = args['recordsize']
    recordsize                  = human_to_bytes(recordsize)

    quota                       = args['quota']
    quota                       = human_to_bytes(quota)

    reservation                 = args['reservation']
    reservation                 = human_to_bytes(reservation)

    sync                        = args['sync']
    logbias                     = args['logbias']
    primarycache                = args['primarycache']
    secondarycache              = args['secondarycache']
    compression                 = args['compression']
    dedup                       = args['dedup']
    target_name                 = args['target']
    if target_name is None and action != 'list_iscsi_sessions':
        target_name = 'auto'

    start_with                  = args['start_with']
    quantity                    = args['quantity']
    zvols_per_target            = args['zvols_per_target']
    increment                   = args['increment']

    cluster_name                = args['cluster']

    share_name                  = args['share_name']     ## change default share name from "auto" to "auto_api_backup_share"
    share_name                  = 'auto_api_backup_share' if 'clone' in action and share_name == 'auto' else share_name

    visible                     = args['visible']
    snapshot_name               = args['snapshot']
    jbod_disks_num              = args['jbod_disks']
    vdev_disks_num              = args['vdev_disks']
    jbods_num                   = args['jbods']
    vdevs_num                   = args['vdevs']
    vdev_type                   = args['vdev']

    disk_wwn                    = args['disk_wwn']

    disk_size_tolerance         = args['tolerance']
    disk_size_tolerance         = int(human_to_bytes(disk_size_tolerance))

    disk_size_range             = args['disk_size_range']
    disk_size_range             = map(int, map(human_to_bytes, disk_size_range)) \
                                    if disk_size_range else disk_size_range

    host_name                   = args['host']
    server_name                 = args['server']
    server_description          = args['description']
    timezone                    = args['timezone']
    ntp                         = args['ntp'].upper()			## ON | OFF, default=ON
    ntp_servers                 = args['ntp_servers']

    nic_name                    = args['nic']
    new_ip_addr                 = args['new_ip']
    new_mask                    = args['new_mask']
    new_gw                      = args['new_gw']
    new_dns                     = args['new_dns']
    bond_type                   = args['bond_type']
    bond_nics                   = args['bond_nics']
    bind_node_password          = args['bind_node_password']
    mirror_nics                 = args['mirror_nics']
    ring_nics                   = args['ring_nics']

    vip_name                    = args['vip_name']
    vip_nics                    = args['vip_nics']
    vip_ip                      = args['vip_ip']
    vip_mask                    = args['vip_mask']

    delay                       = args['delay']
    nodes                       = args['nodes']
    ping_nodes                  = args['ping_nodes']

    scrub_action                = args['scrub_action']
    initialize_action           = args['initialize_action']
    day_of_the_month            = args['day_of_the_month']
    month_of_the_year           = args['month_of_the_year']
    day_of_the_week             = args['day_of_the_week']
    hour                        = args['hour']
    minute                      = args['minute']

    older_than                  = args['older_than']                ## list
    older_than                  = ''.join(older_than)               ## list to string
    older_than                  = human2seconds(older_than)         ## string to seconds

    menu                        = args['menu']
    setup_files                 = args['setup_files']
    all_snapshots               = args['all_snapshots']
    all_dataset_snapshots       = args['all_dataset_snapshots']
    all_zvol_snapshots          = args['all_zvol_snapshots']
    all_snapshots               = True if all_dataset_snapshots or all_zvol_snapshots else all_snapshots
                                  # setting all_snapshots to true if other params need less checks,
                                  # if not all_snapshots, only most recent are listed
    online                      = args['online']

    directory                   = args['directory']
    keep_settings               = args['keep_settings']

    force                       = args['force']
    recovery_import             = args['recovery_import']
    ignore_missing_write_log    = args['ignore_missing_write_log']
    ignore_unfinished_resilver  = args['ignore_unfinished_resilver']

    enabled                     = args['enabled']

    ## volumes use properties dict, but datasets not
    properties                  = dict( sync=sync,
                                        compression=compression,
                                        primarycache=primarycache,
                                        secondarycache=secondarycache,
                                        logbias=logbias,
                                        dedup=dedup,
                                        copies=1)
    
    ## if vdev_type is raidz2 and vdev_disks = 2 * number of jbods
    ## or vdev_type is raidz3 and vdev_disks = 3 * number of jbods
    number_of_disks_in_jbod = 1
    if vdev_type == 'raidz2' and vdev_disks_num/jbods_num == 2 :
        number_of_disks_in_jbod = 2
    if vdev_type == 'raidz3' and vdev_disks_num/jbods_num == 3 :
        number_of_disks_in_jbod = 3

    ## scrub scheduler
    ## set default to 1st of every month at 0:15 AM
    if not day_of_the_month:
        day_of_the_month = '1'
    if not month_of_the_year:
        month_of_the_year = '*'
    if not day_of_the_week:
        day_of_the_week = '*'
    if not hour:
        hour = '0'
    if not minute:
        minute = '15'

    pools_names = pool_name
    if pool_name:
        pool_name = pool_name[0]

    ## start menu if multi-JBODs
    if jbods_num > 1:
        menu = True
    
    ## storage_type   list  ISCSI, FC, SMB, NFS or SMB,NFS
    ## storage_volume_type  ISCSI, FC ='volume'; SMB, NFS ='dataset'
    if storage_type:
        storage_type=[ item.upper() for item in storage_type]
        if len(storage_type)>1:
            if not ('SMB' in storage_type and 'NFS' in storage_type):
                sys_exit_with_timestamp('Error: Only SMB with NFS combination is allowed')
            else:
                if 'FC' in storage_type:
                    sys_exit_with_timestamp('Error: FC setup automation not implemented yet')
        vt = dict(ISCSI='volume',FC='volume',SMB='dataset',NFS='dataset')
        storage_volume_type = vt[storage_type[0]]

    expanded_nodes = []

    if not nodes and not setup_files:
        if action:
            print_help_item(action)
            sys_exit('')
        else:
            sys_exit_with_timestamp('--nodes with valid ip_addr is required')

    ## do not validate IP if batch_setup and first ARGS call (second ARGS call is from batch command processor)
    ## expand nodes list if IP range provided in args
    ## i.e. 192.168.0.220..221 will be expanded to: ["192.168.0.220","192.168.0.221"]
    caller = sys._getframe(1).f_code.co_name      ## caller is  <module>  or  main() function
    if not(caller in '<module>' and action in 'batch_setup'):
        for ip in nodes:
            if ".." in ip:
                expanded_nodes += expand_ip_range(ip)
            else:
                expanded_nodes.append(ip)
        nodes = expanded_nodes
        if action in ('get_destination_flag', 'set_destination_flag', 'list_odp_tasks', 'get_odp_task', 'set_odp_task_state', 'restart_odp_tasks', 'create_volume', 'disk_health', 'list_disks', 'download_logs', 'list_iscsi_sessions', 'create_odp_task', 'modify_odp_task', 'create_snapshot', 'rollback_snapshot', 'delete_volume', 'restore_settings', 'delete_snapshot', 'delete_odp_task', 'list_volumes', 'list_pools', 'list_shares', 'list_iscsi_targets', 'list_iscsi_luns', 'list_fc_targets', 'list_fc_luns', 'list_fc_groups', 'list_fc_initiators', 'list_iscsi_initiators', 'list_iscsi_portals', 'list_vips', 'list_network_interfaces', 'list_network_routes', 'list_dns_servers', 'get_default_gateway', 'list_ntp_servers', 'get_timezone', 'get_system_time', 'get_ntp_status', 'get_hostname', 'get_server_name', 'get_server_description', 'get_product_version', 'get_serial_number', 'get_license_status', 'list_support_plans', 'list_license_extensions', 'get_license_agreement', 'list_cluster_nodes', 'list_cluster_resources', 'get_cluster_status', 'list_cluster_rings', 'list_cluster_ping_nodes', 'list_cluster_remote_disk_paths', 'list_cluster_remote_disks', 'list_cluster_local_disks', 'list_cluster_shared_disks', 'get_cluster_ping_nodes_policy', 'get_cluster_node', 'list_cluster_node_interfaces', 'list_cluster_node_pools', 'get_cluster_node_pool', 'list_cluster_node_fc_targets', 'get_cluster_node_fc_target', 'get_cluster_node_interface', 'get_cluster_node_status', 'get_cluster_ping_node', 'get_cluster_remote_disk_path', 'get_cluster_ring', 'get_cluster_resource', 'get_pool', 'list_pool_disks', 'get_pool_disk', 'list_pool_vdevs', 'get_pool_vdev', 'list_pool_vdev_disks', 'get_pool_vdev_disk', 'get_pool_scrub_status', 'get_pool_scrub_schedule', 'get_pool_trim_status', 'get_pool_initialize_status', 'get_pool_resilver_status', 'get_pool_iostats', 'get_pool_encryption_status', 'get_pool_dedup_status', 'get_pool_autoreplace_status', 'get_pool_import_status', 'get_pool_special_small_blocks', 'get_pool_sysvol_upgrade_status', 'get_pool_license_storage_capacity', 'get_pool_operation', 'get_pool_status', 'get_pool_health', 'get_pool_size', 'get_pool_available', 'get_pool_used', 'get_pool_usage_percent', 'get_pool_available_percent', 'get_pool_capacity', 'get_pool_fragmentation', 'get_pool_expand_size', 'get_pool_autoexpand_status', 'get_pool_failmode', 'get_pool_readonly_status', 'get_pool_multihost_status') and len(nodes) != 1:
            sys_exit_with_timestamp(f'Error: {action} expects one --node')
        ## first node
        node = nodes[0]
        ## True if action msg need to be printed
        to_print_timestamp_msg = dict(zip(nodes,(True for i in nodes)))
        ## validate all-ip-addr => (nodes + new_ip, new_gw, new_dns)
        all_ip_addr = nodes[:]  ## copy
        all_ip_addr = all_ip_addr + ping_nodes if ping_nodes else all_ip_addr
        for ip in [new_ip_addr, new_gw, new_mask] + new_dns if new_dns else []:   ## new_dns is a list
            if ip:
                all_ip_addr.append(ip)
        for ip in all_ip_addr:
            if not valid_ip(ip):
                sys_exit(f"IP address {ip} is invalid")
        ## detect doubles
        doubles =  len(nodes) != len(set(nodes))
        if doubles:
            sys_exit(f"Double IP address: {', '.join(nodes)}")

    ## validate port
    if not 22 <= api_port <= 65535:
        sys_exit(f"Port {api_port} is out of allowed range 22..65535")


#_____________________END_OF_ARGS_____________________#


def wait_for_move_destination_node(test_node):
    repeat = 100
    counter = 0
    time.sleep(5)
    while not api_connection_test_passed(test_node):
        counter += 1
        time.sleep(10)
        print_with_timestamp(f"Waiting for : {test_node}")
        if counter == repeat:   ## timed out
            sys_exit_with_timestamp(f"Time out of waiting for : {test_node}")


def wait_for_zero_unmanaged_pools():
    repeat = 300
    counter = 0
    time.sleep(5)
    while is_node_running_any_unmanaged_pool():
        unmanaged_pools_names = unmanaged_pools()
        print_with_timestamp(f"Unmanaged pools: {','.join(unmanaged_pools_names)}. Wait for managed state")
        counter += 1
        time.sleep(10)
        if counter == repeat:   ## timed out
            unmanaged_pools_names = unmanaged_pools()
            sys_exit_with_timestamp(f"Unmanaged pools: {','.join(unmanaged_pools_names)}")
    if force :
        time.sleep(60) ## need some time to complete all operations


def wait_for_all_cluster_resources_started():
    if not is_cluster_configured():
        return
    repeat = 300 # wait 25min
    counter = 0
    time.sleep(5)
    while not all_cluster_resources_started():
        counter += 1
        time.sleep(10)
        print_with_timestamp(f"Waiting for all cluster resources started")
        if counter == repeat:   ## timed out
            sys_exit_with_timestamp(f"Error: Cluster failed to start all cluster resources")


def wait_for_cluster_started():
    if not is_cluster_configured():
        return
    repeat = 300 # wait 25min
    counter = 0
    time.sleep(5)
    while not is_cluster_started():
        counter += 1
        time.sleep(10)
        print_with_timestamp(f"Waiting for the cluster to start")
        if counter == repeat:   ## timed out
            sys_exit_with_timestamp(f"Error: Cluster failed to start")

def wait_for_pools_online():
    repeat = 300 # wait 25min
    counter = 0
    time.sleep(5)
    online = False
    while not online:
        online = all(pool['health'] in 'ONLINE' for pool in get('/pools'))
        if online:
            break
        counter += 1
        time.sleep(5)
        print_with_timestamp(f"Waiting for all pools ONLINE status")
        if counter == repeat:   ## timed out
            sys_exit_with_timestamp(f"Error: failed to get pools ONLINE status")



def human_to_bytes(value):
    if value:
        value = value.strip('Bb')
        return str(human2bytes(value))
    return value


def bytes2human(n, format='%(value).1f %(symbol)s', symbols='customary'):
    """
    Convert n bytes into a human readable string based on format.
    Symbols can be either "customary", "customary_ext", "iec" or "iec_ext",
    see: http://goo.gl/kTQMs

      >>> bytes2human(0)
      '0.0 B'
      >>> bytes2human(0.9)
      '0.0 B'
      >>> bytes2human(1)
      '1.0 B'
      >>> bytes2human(1.9)
      '1.0 B'
      >>> bytes2human(1024)
      '1.0 K'
      >>> bytes2human(1048576)
      '1.0 M'
      >>> bytes2human(1099511627776127398123789121)
      '909.5 Y'

      >>> bytes2human(9856, symbols="customary")
      '9.6 K'
      >>> bytes2human(9856, symbols="customary_ext")
      '9.6 kilo'
      >>> bytes2human(9856, symbols="iec")
      '9.6 Ki'
      >>> bytes2human(9856, symbols="iec_ext")
      '9.6 kibi'

      >>> bytes2human(10000, "%(value).1f %(symbol)s/sec")
      '9.8 K/sec'

      >>> # precision can be adjusted by playing with %f operator
      >>> bytes2human(10000, format="%(value).5f %(symbol)s")
      '9.76562 K'
    """
    SYMBOLS = {
        'customary'     : ('B', 'K', 'M', 'G', 'T', 'P', 'E', 'Z', 'Y'),
        'customary_ext' : ('byte', 'kilo', 'mega', 'giga', 'tera', 'peta', 'exa',
                           'zetta', 'iotta'),
        'iec'           : ('Bi', 'Ki', 'Mi', 'Gi', 'Ti', 'Pi', 'Ei', 'Zi', 'Yi'),
        'iec_ext'       : ('byte', 'kibi', 'mebi', 'gibi', 'tebi', 'pebi', 'exbi',
                           'zebi', 'yobi'),
    }

    n = int(n)
    if n < 0:
        raise ValueError("n < 0")
    symbols = SYMBOLS[symbols]
    prefix = {}
    for i, s in enumerate(symbols[1:]):
        prefix[s] = 1 << (i+1)*10
    for symbol in reversed(symbols[1:]):
        if n >= prefix[symbol]:
            value = float(n) / prefix[symbol]
            return format % locals()
    return format % dict(symbol=symbols[0], value=n)


def human2bytes(s):
    """
    Author: Giampaolo Rodola' <g.rodola [AT] gmail [DOT] com>
    License: MIT
    """
    SYMBOLS = {
        'customary'     : ('B', 'K', 'M', 'G', 'T', 'P', 'E', 'Z', 'Y'),
        'customary_ext' : ('byte', 'kilo', 'mega', 'giga', 'tera', 'peta', 'exa',
                           'zetta', 'iotta'),
        'iec'           : ('Bi', 'Ki', 'Mi', 'Gi', 'Ti', 'Pi', 'Ei', 'Zi', 'Yi'),
        'iec_ext'       : ('byte', 'kibi', 'mebi', 'gibi', 'tebi', 'pebi', 'exbi',
                           'zebi', 'yobi'),
    }
    init = s
    num = ""
    while s and s[0:1].isdigit() or s[0:1] == '.':
        num += s[0]
        s = s[1:]
    num = float(num)
    letter = s.strip()
    for name, sset in SYMBOLS.items():
        if letter in sset:
            break
    else:
        if letter == 'k':
            ## treat 'k' as an alias for 'K' as per: http://goo.gl/kTQMs
            sset = SYMBOLS['customary']
            letter = letter.upper()
        else:
            raise ValueError("can't interpret %r" % init)
    prefix = {sset[0]:1}
    for i, s in enumerate(sset[1:]):
        prefix[s] = 1 << (i+1)*10
    return int(num * prefix[letter])


def interval_seconds(plan):
    '''
    example plan: plan='1hours=>5minutes,3days=>15minutes'
    function returns minimum interval of the plan in seconds
    '''
    return min([eval(item.split('=>')[-1].replace(
          'seconds',          '*'+str(1)).replace(
          'minutes',         '*'+str(60)).replace(
          'hours',        '*'+str(60*60)).replace(
          'days',      '*'+str(60*60*24)).replace(
          'weeks',   '*'+str(60*60*24*7)).replace(
          'months', '*'+str(60*60*24*30)).replace(
          'years', '*'+str(60*60*24*365)) ) for item in plan.split(',')])


def human2seconds(age):
    '''
    param: human_readable age written with or without spaces with following units:
    year(s),y   month(s),m   week(s),w   day(s),d   hour(s),h   minute(s),min  second(s),sec,s
    Examples:  2m15d  -> two and a half months
               3w1d12h -> three weeks, one day and twelf hours
               2hours30min -> two and a half hours
    '''
    global older_than_string_to_print
    older_than_string_to_print  = ''


    def split_items(age):
        out=''
        previous = '0'
        for char in age:
            if char.isdigit() or char in 'year month week day hour minute second':
                out += '#' + char if char.isdigit() and not previous.isdigit() else char
                previous = char
        return out.split('#')

    def item2seconds(age):
        if age in '0': age = '0sec'
        alpha = age.strip(string.digits)
        seconds = 3600*24*365*99 # 99 years
        if alpha in ('second','minute','hour','day','week','month','year'):
            age = age + 's'
        d={'sec':'seconds', 's':'seconds', 'min':'minutes', 'h':'hours', \
             'd':'days',    'w':'weeks',     'm':'months',  'y':'years'}
        if alpha in d.keys(): age=age.replace(alpha,d[alpha])
        
        #if alpha in 'sec'       : age = age.replace('sec','seconds')
        #if alpha in 's'         : age = age.replace('s','seconds')
        #if alpha in 'min'       : age = age.replace('min','minutes')
        #if alpha in 'h'         : age = age.replace('h','hours')
        #if alpha in 'd'         : age = age.replace('d','days')
        #if alpha in 'w'         : age = age.replace('w','weeks')
        #if alpha in 'm'         : age = age.replace('m','months')
        #if alpha in 'y'         : age = age.replace('y','years')
        
        global older_than_string_to_print
        older_than_string_to_print += age.replace(
            'seconds','-second ').replace(
            'minutes','-minute ').replace(
            'hours',    '-hour ').replace(
            'days',      '-day ').replace(
            'weeks',    '-week ').replace(
            'months',  '-month ').replace(
            'years',    '-year ').strip() + ' '

        try:
            seconds = eval(age.replace(
                'seconds',          '*'+str(1)).replace(
                'minutes',         '*'+str(60)).replace(
                'hours',        '*'+str(60*60)).replace(
                'days',      '*'+str(60*60*24)).replace(
                'weeks',   '*'+str(60*60*24*7)).replace(
                'months', '*'+str(60*60*24*30)).replace(
                'years', '*'+str(60*60*24*365)))
        except (NameError,ValueError):
            print(f"Age:{age} Syntax error")
            print(human2seconds.__doc__)
            sys.exit() ## cannot use print_with_exit as this func is called
                   ## before intialize the print_with_exit
        return seconds

    ##
    return sum([item2seconds(item) for item in split_items(age.lower())])


def snapshot_creation_to_seconds(creation):
    '''
    creation = snapshot creation time in seconds or date-string. Example: 2018-10-14 22:45:3
    '''
    if '-' in creation:
        mytime = creation
        myformat = "%Y-%m-%d %H:%M:%S"
        mydt = datetime.datetime.strptime(mytime, myformat)
        return time.time() - time.mktime(mydt.timetuple())
    return time.time() - float(creation)


def seconds2human(seconds):
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    days, hours = divmod(hours, 24)
    periods = [('days', days),('hours', hours), ('minutes', minutes), ('seconds', seconds)]
    for name,value in periods:
        value = int(value)
        if value == 0:
            continue
        if value == 1:
            return f"{str(value)} {name[:-1]}"
        return f"{str(value)} {name}"


def consecutive_number_generator(increment):
    i = j = start_with
    z = zvols_per_target
    for increment_option in increment_options:
        if increment < zvols_per_target:
            increment = increment_option
    while 1:
        if increment == 1:
            # return example if start_with=10 and zvols_per_target=2
            # (10,10) next (11,10) next (12,11) next (13,11) next (14,12) next (15,12)...
            yield (i, ((i - ((i - start_with) % zvols_per_target) - start_with)/zvols_per_target) + start_with)
        else:
            # return example if start_with=10 and zvols_per_target=2
            # (10,10) next (11,10) next (20,20) next (21,20) next (30,30) next (31,30)...
            yield i, j
        z -= 1
        if z < 1:
            i += (increment - zvols_per_target)
            j = i + 1
            z = zvols_per_target
        i += 1


def initialize_pool_based_consecutive_number_generator():
    global pool_based_consecutive_number_generator
    pool_based_consecutive_number_generator = {}
    cluster_pool_names = get_cluster_pools_names()
    for cluster_pool_name in cluster_pool_names:
        ## add generator for every cluster pool
        pool_based_consecutive_number_generator[cluster_pool_name] = consecutive_number_generator(increment)


def convert_comma_separated_to_list(arg):
    if arg is None:
        return None
    if arg == '':
        return []
    for sep in ',;':
        if sep in arg:
            arg=arg.split(sep)
    if type(arg) is str:
        arg=arg.split() ## no separator, single item arg listnew_dns
    return arg


def count_provided_args(*args):
    return len(args) - args.count(None)


def seconds_to_string(seconds):
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(float(seconds))) if seconds > 0 else '-'


def time_stamp():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def time_stamp_clone_syntax():
    return time.strftime("_%Y-%m-%d_%H-%M-%S")


def print_with_timestamp(msg):
    print(f"{time_stamp()}  {msg}")


def sys_exit_with_timestamp(msg):
    if json_output:
        print(f'{time_stamp()}  {msg}', file=sys.stderr)
    else:
        print_with_timestamp(msg)
        print()
    sys.exit(1)


def sys_exit(msg):
    print('\n\t', msg, file=sys.stderr if json_output else sys.stdout)
    sys.exit(1)


def valid_ip(address):
    if [ch for ch in  address if ch not in '.0123456789']:
        return False
    try:
        host_bytes = address.split('.')
        valid = [int(b) for b in host_bytes]
        valid = [b for b in valid if 0 <= b <= 255]
        return len(host_bytes) == len(valid) == 4
    except:
        return False


def increment_3rd_ip_subnet(address):
    if not valid_ip(address):
        return None
    segments = address.split('.')
    segments[2] = str(int(segments[2])+1)
    new_ip = '.'.join(segments)
    if valid_ip(new_ip):
        return new_ip
    segments[2] = str(0)
    new_ip = '.'.join(segments)
    return new_ip


def expand_ip_range(ip_range):
    start=int(ip_range.split("..")[0].split(".")[-1])
    end=int(ip_range.split("..")[-1])
    base=".".join(ip_range.split(".")[:3])+"."
    ip_list = []
    for i in range(start,end+1):
        ip_list.append(base+str(i))
    return ip_list


def display_delay(msg):

    def backspace(n):
        sys.stdout.write((b'\x08' * n).decode()) # use \x08 char to go back

    for sec in range(delay, 0, -1) :
        print
        s = f"{msg} in {sec:>2} seconds ...          "
        sys.stdout.write(s)                     # just print
        sys.stdout.flush()                      # needed for flush when using \x08
        backspace(len(s))                       # back n chars
        time.sleep(1)


def wait_ping_lost_while_reboot():
    waiting_dots_printed = False
    ## PING
    counter = 0; repeat = 60
    while isinstance(ping3.ping(node),float):
        if counter < 2:
            print_with_timestamp(f"Node {node} stopping the system ...")
        elif counter > 1:
            print('.',end='')
            waiting_dots_printed = True
        counter += 1
        time.sleep(10)
        if counter == repeat:   ## Connection timed out
            sys_exit_with_timestamp(f"Connection timed out: {node}")

    if waiting_dots_printed: print()
    waiting_dots_printed = False


def all_cluster_resources_started():
    return all(resource.get('status') == 'started' for resource in get("/cluster/resources"))


def reboot_nodes(shutdown=False):
    global node
    global action_message
    global api_timeout
    mode = 'shutdown' if shutdown else 'reboot'
    if force:
        api_timeout = 20
    for node in nodes:
        action_message = f"Sending {'Forced ' if force else ''}{mode} request to: {node}"
        wait_for_node()
        display_delay(mode.capitalize())
#        is_cluster = is_cluster_configured()
#        if is_cluster:
#            wait_for_cluster_started()
        if 'batch_setup' in action :
            wait = 1 # 60 if force else 30 
            print_with_timestamp("Wait {wait} sec for failover(move) ...")
            time.sleep(wait) # for test running in loop need time for failover
        wait_for_all_cluster_resources_started()
        wait_for_zero_unmanaged_pools()
        wait_for_pools_online()
        print_with_timestamp(f"{'Forced ' if force else ''}{mode}: {node}")
        time.sleep(5)
        post(f"/power/{mode}", dict(force=force))
        if not force:
            wait_ping_lost_while_reboot()
#        if is_cluster:
#               break


def set_host_server_name(host_name=None, server_name=None, server_description=None):
    global action_message
    action_message = f"Sending host name, server name and server description setting request to: {node}"

    data = dict()
    if host_name:
        data["host_name"] = host_name
    if server_name:
        data["server_name"] = server_name
    if server_description:
        data["server_description"] = server_description

    put('/product',data)

    if host_name:
        print_with_timestamp(f"Set host name: {host_name}")
    if server_name:
        print_with_timestamp(f"Set server name: {server_name}")
    if server_description:
        print_with_timestamp(f"Set server description: {server_description}")


def set_cli(cli_port=22223, cli_password='admin'):
    global action_message
    if enabled:
        action_message = f"Enabling CLI access on: {node}"
    else:
        action_message = f"Disabling CLI access on: {node}"

    data = dict()
    if enabled:
        data["enabled"] = True
        data["password"] = cli_password
        data["port"] = cli_port
    else:
        data["enabled"] = False

    ret = put('/services/cli',data)

    if enabled:
        print_with_timestamp(f"CLI access enabled on: {node}")
    else:
        print_with_timestamp(f"CLI access disabled on: {node}")


def set_time(timezone=None, ntp=None, ntp_servers=None):
    global action_message
    action_message = f"Sending time settings request to: {node}"

    data = dict()
    if timezone:
        data["timezone"] = timezone
    if ntp == "OFF":
        data["daemon"] = False
    if ntp == "ON":
        data["daemon"] = True
    if ntp_servers:
        data["servers"] = ntp_servers

    ## exit if DNS is missing
    dns = get_dns()
    if ntp == 'ON' and not dns:
        sys_exit_with_timestamp(f"Cannot set NTP. Missing DNS setting on node: {node}")

    ## PUT
    put('/time',data)

    if error:
        print_with_timestamp(f"Cannot set NTP. Error: {error}")

    if timezone:
        print_with_timestamp(f"Set timezone: {timezone}")
    if ntp == 'ON':
        print_with_timestamp("Set time from NTP: Yes")
    if ntp_servers:
        print_with_timestamp(f"Set NTP servers: {' '.join(ntp_servers)}")


def add_fields_seperator(fields,fields_length,seperator_length):
    for key in fields_length:
        fields_length[key] +=  seperator_length
    ## The very first field is aligned to the right,
    ## and all next fields are aligned to the right.
    ## It looks like double separator, need to remove it.
    fields_length[fields[0]] -= seperator_length
    return fields_length


def natural_sub_dict_sort_by_name_key(items):

    if items and isinstance(items,list) and isinstance(items[0],dict) and 'name' in items[0].keys():
        format_string = '{0:0>'+str(max((len(item['name']) for item in items)))+'}' #natural sorting
        items.sort(key=lambda k : format_string.format(str(k['name'])).lower())     #human sort
        return items
    else:
        return items


def natural_list_sort(items):
    if items and isinstance(items,list):
        format_string = '{0:0>'+str(max((len(item) for item in items)))+'}' ## natural sorting
        items.sort(key=lambda k : format_string.format(str(k)).lower())     ## human sort
        return items
    else:
        return items


def print_volumes_details(header,fields):
    pools = get('/pools')
    pools.sort(key=lambda k : k['name'])
    fields_length={}
    for pool in pools:
        is_field_separator_added = False
        ## reset dict to zero, origin field is used by clones
        fields_length = fields_length.fromkeys(fields+('origin',), 0)
        endpoint = f"/pools/{pool['name']}/volumes"
        volumes = get(endpoint)     ## ZVOLs
        if not volumes:
            continue			## SKIP if no vol
        is_origin = any([volume['origin'] for volume in volumes])
        if is_origin:
            header,fields = header+('origin',),fields+('origin',)
        for volume in volumes:
            for i,field in enumerate(fields):
                value = '-'
                if field in ('volblocksize', 'volsize', 'used', 'available'):
                    volume[field] =  bytes2human(volume[field], format='%(value).0f%(symbol)s', symbols='customary')
                if field in volume.keys():
                    value = str(volume[field])
                current_max_field_length = max(len(header[i]), len(value))
                if current_max_field_length > fields_length[field]:
                    fields_length[field] = current_max_field_length

        if not is_field_separator_added:
            fields_length = add_fields_seperator(fields,fields_length,3)
            is_field_separator_added = True

        header_format_template  = '{:_<' + '}{:_>'.join([str(fields_length[field]) for field in fields]) + '}'
        field_format_template   =  '{:<' +  '}{:>'.join([str(fields_length[field]) for field in fields]) + '}'

        print()
        print( header_format_template.format( *(header)))

        for volume in volumes:
            volume_details = []
            for field in fields:
                value = '-'
                if field in volume.keys():
                    value = str(volume[field])
                    if value in ('None',):
                        value = '-'
                volume_details.append(value)
            print(field_format_template.format(*volume_details))


def print_nas_volumes_details(header,fields):
    pools = get('/pools')
    pools.sort(key=lambda k : k['name'])
    fields_length={}
    for pool in pools:
        is_field_separator_added = False
        fields_length = fields_length.fromkeys(fields+('origin',), 0)  ## reset dict to zero, origin field is used by clones
        endpoint = f"/pools/{pool['name']}/nas-volumes"
        volumes = get(endpoint) ## datasets
        if not volumes:
            continue			## SKIP if no vol
        is_origin = any([volume['origin'] for volume in volumes])
        if is_origin:
            header,fields = header+('origin',),fields+('origin',)
        for volume in volumes:
            for i,field in enumerate(fields):
                value = '-'
                if field in ('recordsize',):
                    volume[field] =  bytes2human(volume[field], format='%(value).0f%(symbol)s', symbols='customary')
                if field in volume.keys():
                    value = str(volume[field])
                current_max_field_length = max(len(header[i]), len(value))
                if current_max_field_length > fields_length[field]:
                    fields_length[field] = current_max_field_length

        if not is_field_separator_added:
            fields_length = add_fields_seperator(fields,fields_length,3)
            is_field_separator_added = True

        header_format_template  = '{:_<' + '}{:_>'.join([str(fields_length[field]) for field in fields]) + '}'
        field_format_template   =  '{:<' +  '}{:>'.join([str(fields_length[field]) for field in fields]) + '}'

        print()
        print( header_format_template.format( *(header)))

        for volume in volumes:
            volume_details = []
            for field in fields:
                value = '-'
                if field in volume.keys():
                    value = str(volume[field])
                    if value in ('None',):
                        value = '-'
                volume_details.append(value)
            print(field_format_template.format(*volume_details))


def delete_clones(vol_type):
    global action_message
    action_message = f"Sending delete clones request to: {node}"
    clones = get_all_volume_clones_older_than_given_age(vol_type)
    if clones:
        for clone in clones:
            clone_name = clone[0]
            print_with_timestamp(f"Clone: {clone_name} of {pool_name} {volume_name} will be deleted")
        display_delay('DELETING clones ...')
        print()
        for clone in clones:
            clone_name = clone[0]
            snapshot_name = clone[3]
            resp = delete_clone(vol_type,clone_name, snapshot_name)
            if error:
                print_with_timestamp(f"Cannot delete clone: {clone_name} of {pool_name} {volume_name}")
            else:
                print_with_timestamp(f"Clone: {clone_name} of {pool_name} {volume_name} has been deleted")
    else:
        _older_than_string_to_print = ' '.join(sorted(older_than_string_to_print.split(), key=lambda item: time_periods.index(item.split('-')[-1])))
        print_with_timestamp(f"No clones older than {_older_than_string_to_print} found on {pool_name} {volume_name}")


def delete_clone(vol_type,clone_name, snapshot_name):
    data = dict(umount=True, force_umount=True)
    if vol_type in 'volume':
        delete( f"/pools/{pool_name}/volumes/{volume_name}/snapshots/{snapshot_name}/clones/{clone_name}", data)
    if vol_type in 'dataset':
        delete( f"/pools/{pool_name}/nas-volumes/{volume_name}/snapshots/{snapshot_name}/clones/{clone_name}", data)
    return False if error else True


def get_all_volume_clones_older_than_given_age(vol_type):
    if vol_type in 'volume':
        volumes = get( f"/pools/{pool_name}/volumes" )
    if vol_type in 'dataset':
        volumes = get( f"/pools/{pool_name}/nas-volumes" )

    clones_origin_names = [(volume['name'],volume['origin'].replace('@','/').split('/')) for volume in volumes if volume['is_clone'] and snapshot_creation_to_seconds(volume['creation']) > older_than]
    # Example: [(u'clone-zvol00', [u'Pool-0', u'zvol00', u'autosnap_2019-08-15-193200'])]
    clones_pools_volumes_snapshots = [(item[0],item[1][0],item[1][1],item[1][2]) for item in clones_origin_names]
    # Example: [(u'clone-zvol00', u'Pool-0', u'zvol00', u'autosnap_2019-08-15-193200')]

    ## filter-out clones of other volumes than volume_name
    clones_pools_volumes_snapshots = [item for item in  clones_pools_volumes_snapshots if item[2] in volume_name]
    return clones_pools_volumes_snapshots


def delete_snapshots(vol_type):
    global action_message
    action_message = f"Sending delete snapshots request to: {node}"
    #snapshots_names = get_snapshots_names()
    snapshots_names = get_all_volume_snapshots_older_than_given_age(vol_type)
    display_delay('DELETING snapshot ...')
    print()

    for snapshot_name in snapshots_names:
        delete_snapshot(vol_type,snapshot_name)
        if error:
            print_with_timestamp(f"Cannot delete snapshot: {snapshot_name}")
        else:
            print_with_timestamp(f"Snapshot: {snapshot_name} deleted")


def delete_snapshot(vol_type, snapshot_name):
    collection = 'volumes' if vol_type == 'volume' else 'nas-volumes'
    pool = quote(pool_name, safe='')
    volume = quote(volume_name, safe='')
    snapshot = quote(snapshot_name, safe='')
    delete(f'/pools/{pool}/{collection}/{volume}/snapshots/{snapshot}')
    return error == ''


def delete_named_snapshot():
    vol_type = check_given_volume_name()
    name = f'{pool_name}/{volume_name}@{snapshot_name}'
    if not delete_snapshot(vol_type, snapshot_name):
        sys_exit_with_timestamp(f'Error: Could not delete {name}: {error or "no response"}')
    print_with_timestamp(f'Deleted snapshot {name}')


def get_snapshot_clones(snapshot_name):
    clones = clones_names = None
    if vol_type in 'volume':
        clones = get(f"/pools/{pool_name}/volumes/{volume_name}/snapshots/{snapshot_name}/clones")
    if vol_type in 'dataset':
        clones = get(f"/pools/{pool_name}/nas-volumes/{volume_name}/snapshots/{snapshot_name}/clones")
    if clones:
        clones_names = [clone['full_name'] for clone in clones]
    return clones_names or []


def get_all_volume_snapshots_older_than_given_age(vol_type):
    snapshots = snapshots_names =  None
    if vol_type in 'volume':
        snapshots = get(f"/pools/{pool_name}/volumes/{volume_name}/snapshots?page=0&per_page=0&sort_by=name&order=asc")
        if snapshots:
            # snapshots['entries'][0]['creation'] -> u'2019-8-15 14:0:1'
            snapshots_names = [snapshot['name'] for snapshot in snapshots['entries'] if snapshot_creation_to_seconds(snapshot['creation']) > older_than]
    if vol_type in 'dataset':
        snapshots = get(f"/pools/{pool_name}/nas-volumes/{volume_name}/snapshots?page=0&per_page=0&sort_by=name&order=asc")
        if snapshots:
            try:
                snapshots_names = [snapshot['name'] for snapshot in snapshots['entries'] for prop_item in snapshot['properties'] if prop_item['name']=='creation' and snapshot_creation_to_seconds(prop_item['value']) > older_than]
            except KeyError:
                snapshots_names = [snapshot['name'] for snapshot in snapshots['entries'] if snapshot_creation_to_seconds(snapshot['creation']) > older_than]
    return snapshots_names or []


def snapshot_property(snapshot, key):
    properties = snapshot.get('properties')
    if isinstance(properties, list):
        properties = {item['name']: item.get('value') for item in properties if isinstance(item, dict) and 'name' in item}
    if not isinstance(properties, dict):
        properties = {}

    value = properties.get(key)
    return snapshot.get(key) if value is None else value


def snapshot_display_value(snapshot, field):
    value = snapshot_property(snapshot, 'creation' if field == 'age' else field)
    if value in (None, '', 'None', '-'):
        return '-'
    if field == 'age':
        try:
            return seconds2human(snapshot_creation_to_seconds(str(value))) or '-'
        except (ValueError, OverflowError):
            return '-'
    if field in ('referenced', 'written') and str(value).isdigit():
        return bytes2human(value, format='%(value).0f%(symbol)s', symbols='customary')
    return str(value)


def print_nas_snapshots_details(header,fields):
    global pool_name
    pools = get('/pools')
    is_field_separator_added = False
    fields_length = {}.fromkeys(fields, 0)
    for pool in pools:
        snapshot_exist = False
        pool_name = pool['name']
        nas_volumes = get_nas_volumes_names()
        if not nas_volumes:
            continue            ## SKIP if no vol
        for nas_volume in nas_volumes:
            snapshots = get(f"/pools/{pool_name}/nas-volumes/{nas_volume}/snapshots?page=0&per_page=10&sort_by=name&order=asc")
            if not snapshots or not snapshots['results'] or snapshots['results']== 0: continue
            snapshot_exist = True
            for snapshot in snapshots['entries']:
                snapshot_name = pool_name + '/' + nas_volume + '@' + snapshot['name']  ## pool/vol@snap
                for i,field in enumerate(fields):
                    value = snapshot_name if field == 'name' else snapshot_display_value(snapshot, field)
                    current_max_field_length = max(len(header[i]), len(value))
                    if current_max_field_length > fields_length[field]:
                        fields_length[field] = current_max_field_length
        if not snapshot_exist:
            continue            ## SKIP if no snap
        if not is_field_separator_added:
            fields_length = add_fields_seperator(fields,fields_length,3)
            is_field_separator_added = True

        header_format_template  = '{:_<' + '}{:_>'.join([str(fields_length[field]) for field in fields]) + '}'
        field_format_template   =  '{:<' +  '}{:>'.join([str(fields_length[field]) for field in fields]) + '}'

        print()
        print(header_format_template.format( *(header)))

        for nas_volume in nas_volumes:
            snapshot_details = []
            snapshots = get(f"/pools/{pool_name}/nas-volumes/{nas_volume}/snapshots?page=0&per_page=0&sort_by=name&order=asc")
            if not snapshots or not snapshots['results'] or snapshots['results']== 0: continue
            for snapshot in snapshots['entries']:
                snapshot_details = []
                snapshot_name = pool_name + '/' + nas_volume + '@' + snapshot['name']  ## pool/vol@snap
                for field in fields:
                    value = snapshot_name if field == 'name' else snapshot_display_value(snapshot, field)
                    snapshot_details.append(value)
                if snapshot_details:
                    print_out = field_format_template.format(*snapshot_details)
                    if all_snapshots:
                        print(print_out)
            if not all_snapshots:
                print(print_out)
            if all_snapshots:
                print()
        fields_length = {}.fromkeys(fields, 0)
        is_field_separator_added = False


def print_san_snapshots_details(header,fields):
    global pool_name
    pools = get('/pools')
    is_field_separator_added = False
    fields_length = {}.fromkeys(fields, 0)
    for pool in pools:
        snapshot_exist = False
        pool_name = pool['name']
        san_volumes = get_san_volumes_names()
        if not san_volumes:
            continue            ## SKIP if no vol
        for san_volume in san_volumes:
            snapshots = get(f"/pools/{pool_name}/volumes/{san_volume}/snapshots?page=0&per_page=10&sort_by=name&order=asc")
            if not snapshots or not snapshots['results'] or snapshots['results']== 0: continue
            snapshot_exist = True
            for snapshot in snapshots['entries']:
                snapshot_name = pool_name + '/' + san_volume + '@' + snapshot['name']  ## pool/vol@snap
                for i,field in enumerate(fields):
                    value = snapshot_name if field == 'name' else snapshot_display_value(snapshot, field)
                    current_max_field_length = max(len(header[i]), len(value))
                    if current_max_field_length > fields_length[field]:
                        fields_length[field] = current_max_field_length
        if not snapshot_exist:
            continue            ## SKIP if no snap
        if not is_field_separator_added:
            fields_length = add_fields_seperator(fields,fields_length,3)
            is_field_separator_added = True

        header_format_template  = '{:_<' + '}{:_>'.join([str(fields_length[field]) for field in fields]) + '}'
        field_format_template   =  '{:<' +  '}{:>'.join([str(fields_length[field]) for field in fields]) + '}'

        print()
        print(header_format_template.format( *(header)))

        for san_volume in san_volumes:
            snapshot_details = []
            snapshots = get(f"/pools/{pool_name}/volumes/{san_volume}/snapshots?page=0&per_page=0&sort_by=name&order=asc")
            if not snapshots or not snapshots['results'] or snapshots['results']== 0: continue
            for snapshot in snapshots['entries']:
                snapshot_details = []
                snapshot_name = pool_name + '/' + san_volume + '@' + snapshot['name']  ## pool/vol@snap
                for field in fields:
                    value = snapshot_name if field == 'name' else snapshot_display_value(snapshot, field)
                    snapshot_details.append(value)
                if snapshot_details:
                    print_out = field_format_template.format(*snapshot_details)
                    if all_snapshots:
                        print(print_out)
            if not all_snapshots:
                print(print_out)
            if all_snapshots:
                print()
        fields_length = {}.fromkeys(fields, 0)
        is_field_separator_added = False


def print_pools_details(header,fields):
    pools = get('/pools')
    if not pools: return
    fields_length={}
    for field in fields:
        fields_length[field]=0
    for pool in pools:
        for i,field in enumerate(fields):
            value = '-'
            if field in ('size','available'):
                pool[field] =  round(float(pool[field])/pow(1024,4),2)
            if field in ('iostats'):
                pool[field] =  str(pool[field]).replace("u'","").replace("{","").replace("}","").replace("'","")
            if field in pool.keys():
                value = str(pool[field])
            current_max_field_length = max(len(header[i]), len(value)) 
            if current_max_field_length > fields_length[field]:
                fields_length[field] = current_max_field_length

    fields_length = add_fields_seperator(fields,fields_length,3)

    header_format_template  = '{:_>' + '}{:_>'.join([str(fields_length[field]) for field in fields]) + '}'
    field_format_template   =  '{:>' +  '}{:>'.join([str(fields_length[field]) for field in fields]) + '}'

    print()
    if len(pools):
        print( header_format_template.format( *(header)))
    else:
        print('\tNo imported/active pools found')

    for pool in pools:
        pool_details = []
        for field in fields:
            value = '-'
            if field in pool.keys():
                value = str(pool[field])
                if value in ('None',):
                    value = '-'
            pool_details.append(value)
        print(field_format_template.format(*pool_details))


def print_scrub_pools_details(header,fields):
    global node
    global pool_name
    to_print_timestamp_msg[node] = False

    if pools_names:
        pools_names_to_scrub = pools_names
        cluster_pools_names = get_cluster_pools_names()
        for pool_name in pools_names_to_scrub:
            if pool_name not in cluster_pools_names:
                sys_exit_with_timestamp(f"Error: {pool_name} does not exist on node: {node}")
    else:
        pools_names_to_scrub = get_cluster_pools_names()
    pools_names_to_scrub.sort()

    pools = [] ## list of pools scrub details
    for pool_name in pools_names_to_scrub:
        node = get_active_cluster_node_address_of_given_pool(pool_name)
        to_print_timestamp_msg[node] = False
        endpoint = f"/pools/{pool_name}"
        scan_details = get(endpoint)['scan']
        scan_details['pool'] = pool_name
        ## init pool dict
        pool = dict(zip(fields,list('-'*len(fields))))
        for key in scan_details.keys():
            value = scan_details[key]
            value = seconds_to_string(value) if key in ('start_time','end_time') else str(value)
            pool[key] = value
        pools.append(pool)

    fields_length={}
    for field in fields:
        fields_length[field]=0
    for pool in pools:
        for i,field in enumerate(fields):
            value = '-'
            if field in pool.keys():
                value = str(pool[field])
            current_max_field_length = max(len(header[i]), len(value))
            if current_max_field_length > fields_length[field]:
                fields_length[field] = current_max_field_length

    fields_length = add_fields_seperator(fields,fields_length,3)

    header_format_template  = '{:_>' + '}{:_>'.join([str(fields_length[field]) for field in fields]) + '}'
    field_format_template   =  '{:>' +  '}{:>'.join([str(fields_length[field]) for field in fields]) + '}'

    print()
    if len(pools):
        print( header_format_template.format( *(header)))
    else:
        print('\tNo imported/active pools found')

    for pool in pools:
        pool_details = []
        for field in fields:
            value = '-'
            if field in pool.keys():
                value = str(pool[field])
                if value in ('None',):
                    value = '-'
            pool_details.append(value)
        print(field_format_template.format(*pool_details))


def print_interfaces_details(header,fields):

    interfaces = get('/network/interfaces')
    interfaces.sort(key=lambda k : k['name'])

    fields_length={}
    for field in fields:
        fields_length[field]=0
    for interface in interfaces:
        for i,field in enumerate(fields):
            value = '-'
            if field in ('negotiated_speed','speed'):
                if isinstance(interface[field],int):
                    interface[field] /= 1000
            if field in interface.keys():
                value = str(interface[field])
            current_max_field_length = max(len(header[i]), len(value)) 
            if current_max_field_length > fields_length[field]:
                fields_length[field] = current_max_field_length

    fields_length = add_fields_seperator(fields,fields_length,3)

    header_format_template  = '{:_>' + '}{:_>'.join([str(fields_length[field]) for field in fields]) + '}'
    field_format_template   =  '{:>' +  '}{:>'.join([str(fields_length[field]) for field in fields]) + '}'

    print()
    print( header_format_template.format( *(header)))

    for interface in interfaces:
        interface_details = []
        for field in fields:
            value = '-'
            if field in interface.keys():
                value = str(interface[field])
                if value in ('None',):
                    value = '-'
            interface_details.append(value)
        print(field_format_template.format(*interface_details))


def set_default_gateway():
    global action_message
    action_message = f"Sending default gateway setting request to: {node}"
    ## PUT
    put('/network/default-gateway', dict(interface=nic_name))
    ## GET
    dgw_interface = None
    dgw_interface = get('/network/default-gateway')['interface']
    if dgw_interface is None:
        print_with_timestamp('No default gateway set')
    else:
        print_with_timestamp(f"Default gateway set to: {dgw_interface}")


def set_dns(dns):
    global action_message
    action_message = f"Sending DNS setting request to: {node}"
    ## PUT
    put('/network/dns', dict(servers=dns))
    if error:
        print_with_timestamp(f"Error: setting DNS. {error}")
    print_with_timestamp(f"DNS set to: {', '.join(dns)}")


def get_dns():
    dns = None
    endpoint = '/network/dns'
    ## GET
    dns = get(endpoint)
    if error:
        print_with_timestamp(f"Error: getting DNS. {error}")
    if dns is None:
        return None
    if len(dns['servers']) == 0:
        return None
    return dns['servers']


def set_scrub_scheduler():
    global node
    global action_message
    action_message = f"Sending set scrub schedule request to: {node}"
    _pools_names = []
    if pool_name:
        _pools_names.append(pool_name)
    else:
        _pools_names = get_cluster_pools_names()
    incr = int(28 / len(_pools_names))
    _day_of_the_month = day_of_the_month
    for _pool_name in sorted(_pools_names):
        data = dict(day_of_the_month=_day_of_the_month, month_of_the_year=month_of_the_year,
                    day_of_the_week=day_of_the_week, hour=hour, minute=minute)
        _node = get_active_cluster_node_address_of_given_pool(_pool_name)
        if _node:
            node = _node
        else:
            continue
        post(f"/pools/{_pool_name}/scrub/scheduler", data)
        print_with_timestamp(f"Scrub schedule set for: {_pool_name} on {node}")


def scrub():
    global node
    global action_message
    global pool_name
    action_message = f"Sending scrub {scrub_action} request to: {node}"
    if pools_names:
        pools_names_to_scrub = pools_names
        cluster_pools_names = get_cluster_pools_names()
        for pool_name in pools_names_to_scrub:
            if pool_name not in cluster_pools_names:
                sys_exit_with_timestamp(f"Error: {pool_name} does not exist on node: {node}")
    else:
        pools_names_to_scrub = get_cluster_pools_names()
    pools_names_to_scrub.sort()
    for pool_name in pools_names_to_scrub:
        to_print_timestamp_msg[node] = False
        node = get_active_cluster_node_address_of_given_pool(pool_name)
        to_print_timestamp_msg[node] = True
        if scrub_action in ('start','stop'):
            endpoint = f"/pools/{pool_name}/scrub"
            action_message = f"Sending scrub request to {pool_name} on : {node}"
            post(endpoint, dict(action=scrub_action))

    ## print scrub pools details
    header= tuple('pool  state  scrub_start_time  end_time  rate  mins_left  examined  %        total'.split())
    fields= tuple('pool  state  start_time        end_time  rate  mins_left  examined  percent  total'.split())
    print_scrub_pools_details(header,fields)


def initialize():
    global node
    global action_message
    global pool_name
    action_message = f"Sending initialize {initialize_action} request to: {node}"
    if pools_names:
        pools_names_to_initialize = pools_names
        cluster_pools_names = get_cluster_pools_names()
        for pool_name in pools_names_to_initialize:
            if pool_name not in cluster_pools_names:
                sys_exit_with_timestamp(f"Error: {pool_name} does not exist on node: {node}")
    else:
        pools_names_to_initialize = get_cluster_pools_names()
    pools_names_to_initialize.sort()
    for pool_name in pools_names_to_initialize:
        to_print_timestamp_msg[node] = False
        node = get_active_cluster_node_address_of_given_pool(pool_name)
        to_print_timestamp_msg[node] = True
        if initialize_action in ('start', 'cancel', 'suspend'):
            endpoint = f"/pools/{pool_name}/initialize"
            action_message = f"Sending initialize {initialize_action} request to {pool_name} on : {node}"
            post(endpoint, dict(action=initialize_action), api_version='v4')

    ## print initialize pools details : not impemented yet
    #    header = tuple('pool  state  initialize_start_time  end_time  rate  mins_left  examined  %        total'.split())
    #    fields = tuple('pool  state  start_time              end_time  rate  mins_left  examined  percent  total'.split())
    #    print_initialize_pools_details(header, fields)



def export():
    global node
    global action_message
    global pool_name
    action_message = f"Sending export pool {pool_name} request to: {node}"
    if pools_names:
        pools_names_to_export = pools_names
        cluster_pools_names = get_cluster_pools_names()
        for pool_name in pools_names_to_export:
            if pool_name not in cluster_pools_names:
                sys_exit_with_timestamp(f"Error: {pool_name} does not exist on node: {node}")
    else:
        pools_names_to_export = get_cluster_pools_names()
    pools_names_to_export.sort()
    for pool_name in pools_names_to_export:
        to_print_timestamp_msg[node] = False
        node = get_active_cluster_node_address_of_given_pool(pool_name)
        to_print_timestamp_msg[node] = True
        display_delay('Export')
        endpoint = f"/pools/{pool_name}/export"
        action_message = f"Sending export request to {pool_name} on : {node}"
        # P O S T
        post(endpoint)


def get_pools_names():
    pools = get('/pools')
    if pools:
        return [pool['name'] for pool in pools]
    return []


def get_cluster_pools_names():
    global node
    cluster_pools_names = []
    cluster_nodes = get_cluster_nodes_addresses()
    for node in cluster_nodes:
        pools = get('/pools')
        if pools:
            cluster_pools_names += [pool['name'] for pool in pools]
    return cluster_pools_names


def get_active_cluster_node_address_of_given_pool(pool_name):
    global node
    active_node = ''
    cluster_nodes = get_cluster_nodes_addresses()
    for node in cluster_nodes:
        pools = get('/pools')
        pool_names = [pool['name'] for pool in pools]
        if pool_name in pool_names:
            active_node = node
            break
    return active_node


def is_cluster_configured():
    return bool(get('/cluster/nodes'))


def is_cluster_started():
    result = ''
    result = get('/cluster')
    # {u'status': u'started', u'enabled': True}
    result = result['status'] if result else ''
    return bool('started' in result)


def is_node_running_any_unmanaged_pool():
    result = get('/licenses/extensions')
    if result:
        if 'ha' not in [item['type'][0:2] for item in result.values()]:
            return False
    else:
        print_with_timestamp(f"REST API GET/licenses/extensions on: {node} FAILED")
        return True  ## result is '', no proper answer, let us assume True

    result = None
    result = get('/cluster/resources')
    if result:
        number_of_unmanaged_pools = [item['managed'] for item in result].count(False)
        return number_of_unmanaged_pools > 0

    ## result is '', cluster configured but no proper answer
    print_with_timestamp(f"REST API GET/cluster/resources on: {node} FAILED")
    return True


def managed_pools():
    result = get('/cluster/resources')
    if result:
        return [item['name'] for item in result if item['managed']]
    return []


def unmanaged_pools():
    result = get('/cluster/resources')
    if result:
        return [item['name'] for item in result if not item['managed']]
    return []


def get_host_name():
    return get('/product')["host_name"]


def generate_iscsi_target_and_volume_name(pool_name):
#    host_name = get('/product')["host_name"]
    host_name = get_host_name()
    if cluster_name:
        host_name = cluster_name
    consecutive_integer_tuple = next(pool_based_consecutive_number_generator[pool_name])
    consecutive_integer_volume, consecutive_integer_target = consecutive_integer_tuple
    consecutive_string_volume = "{:0>3}".format(consecutive_integer_volume)
    consecutive_string_target = "{:0>3}".format(consecutive_integer_target)
    ## target name MUST use lower case only 
    iscsi_target_name = "iqn.{}.iscsi:{}.target{}".format(time.strftime("%Y-%m"), host_name.lower(), consecutive_string_target)
    if is_cluster_configured():
        # default cluster name = ha-00
        iscsi_target_name = iscsi_target_name.replace(host_name,cluster_name if cluster_name else 'ha-00')
    volume_name = "zvol{}".format(consecutive_string_volume)
    return (iscsi_target_name, volume_name)


def generate_share_and_volume_name(pool_name):
    consecutive_integer_tuple = next(pool_based_consecutive_number_generator[pool_name])
    consecutive_integer = consecutive_integer_tuple[0]
    consecutive_string = "{:0>3}".format(consecutive_integer)
    share_name = "data{}".format(consecutive_string)
    volume_name = "vol{}".format(consecutive_string)
    return (share_name, volume_name)


def get_iscsi_targets_names():
    targets= get(f"/pools/{pool_name}/san/iscsi/targets")
    if targets:
        return [target['name'] for target in targets]
    return []


def get_nas_volumes_names():
    nas_volumes = get(f"/pools/{pool_name}/nas-volumes")
    if nas_volumes:
        return natural_list_sort([nas_volume['name'] for nas_volume in nas_volumes])
    return []


def get_san_volumes_names():
    san_volumes = get(f"/pools/{pool_name}/volumes")
    if san_volumes:
        return natural_list_sort([san_volume['name'] for san_volume in san_volumes])
    return []

def get_san_volume_size():
    volume_properties = get(f"/pools/{pool_name}/volumes/{volume_name}/properties")
    return [ property_item['value'] for property_item in volume_properties if 'volsize' in property_item['name']][0]

def get_nic_name_of_given_ip_address(ip_address):
    interfaces = get('/network/interfaces')
    return next((interface['name'] for interface in interfaces if interface['address'] == ip_address), None)


def get_mac_address_of_given_nic(nic):
    interfaces = get('/network/interfaces')
    return next((interface['mac_address'] for interface in interfaces if interface['name'] == nic), None)


def get_bond_slaves(bond_name):
    ''' return list of slaves NICs'''
    interfaces = get('/network/interfaces')
    return next((interface['slaves'] for interface in interfaces if interface['name'] == bond_name), None)


def get_interface_ip_addr(interface_name):
    ''' return IP of given bond'''
    interfaces = get('/network/interfaces')
    return next((interface['address'] for interface in interfaces if interface['name'] == interface_name), None)


def get_interface_gw_ip_addr(interface_name):
    ''' return IP of given bond'''
    interfaces = get('/network/interfaces')
    return next((interface['gateway'] for interface in interfaces if interface['name'] == interface_name), None)


def get_interface_netmask(interface_name):
    ''' return IP of given bond'''
    interfaces = get('/network/interfaces')
    return next((interface['netmask'] for interface in interfaces if interface['name'] == interface_name), None)


def get_ring_interface_of_first_node():
    ''' output = get('/cluster/rings')
    [{u'status': u'ok', u'interfaces': [{u'interface': u'bond0', u'node_id': u'f46f6d14'},
                        {u'interface': u'bond0', u'node_id': u'ae4b08ce'}], u'id': 0}]
    '''
    n = 30
    while n:
        output = get('/cluster/rings')
        if output:
            return output[0]['interfaces'][0]['interface']
        n -= 1
        time.sleep(1)
    ## get return empty list
    sys_exit_with_timestamp('Error getting ring interface: Cluster not bound yet')


def get_number_of_rings():
    rings = get('/cluster/rings')
    return len([ ring['interfaces'][0]['interface'] for ring in rings ])

def get_rings():
    ''' rings = get('/cluster/rings')
    [{u'status': u'n/a', u'interfaces': [{u'interface': u'bond0', u'node_id': u'e5c83031'}, {u'interface': u'bond0', u'node_id': u'e2cb9ad2'}],u'id': 0},
     {u'status': u'n/a', u'interfaces': [{u'interface': u'eth3', u'node_id': u'e5c83031'}, {u'interface': u'eth3', u'node_id': u'e2cb9ad2'}], u'id': 1}]
    '''
    n = 30; rings = []
    while n:
        rings = get('/cluster/rings')
        if rings:
            break
        n -= 1
        time.sleep(1)
    if len(rings) == 2:
        first_ring =  rings[0]['interfaces'][0]['interface'],rings[0]['interfaces'][1]['interface']
        second_ring = rings[1]['interfaces'][0]['interface'],rings[1]['interfaces'][1]['interface']
    elif len(rings) == 1:
        first_ring =  rings[0]['interfaces'][0]['interface'],rings[0]['interfaces'][1]['interface']
        second_ring = []
    elif len(rings) == 0:
        first_ring = []
        second_ring = []
    return tuple(first_ring), tuple(second_ring)


def get_cluster_nodes_addresses():
    global is_cluster
    resp = get('/cluster/nodes')
    ## single-node  [{u'localnode': True, u'status': None, u'hostname': u'node-32', u'reachable': True, u'address': u'127.0.0.1', u'id': u'5c913a76'}]
    ## cluster      [{u'localnode': False, u'status': u'online', u'hostname': u'node-81-ha00', u'reachable': True, u'address': u'192.168.0.81', u'id': u'8e126ece'},
    ##               {u'localnode': True, u'status': u'online', u'hostname': u'node-80-ha00', u'reachable': True, u'address': u'192.168.0.80', u'id': u'67596e40'}]
    if type(resp) is list and len(resp) > 1 :
        is_cluster = True
        resp.sort(key=lambda item:item['localnode'],reverse=True)
        return [item['address'] for item in resp]
    is_cluster = False
    return [node]  ## the node as single item list


def get_cluster_node_id(node):

    result = get('/cluster/nodes')
    result = result if result else []
    if len(result) > 1:
        return [ cluster_node['id'] for cluster_node in result if cluster_node['address'] in node][0]
    ## cluster not configured yet
    sys_exit_with_timestamp('Error: Cluster not bound yet')

#    if len(result) < 2:
##   cluster not configured yet
#        sys_exit_with_timestamp('Error: Cluster not bound yet')
#    else:
#       return [ cluster_node['id'] for cluster_node in result if cluster_node['address'] in node][0]


def get_cluster_nodes_ids():

    result = get('/cluster/nodes')
    result = result if result else []

    if len(result) < 2:
        single_node_cluster_id = result[0]['id']    ## NO cluster, just single node
        return single_node_cluster_id

    cluster_id_local  = [ cluster_node['id'] for cluster_node in result if     cluster_node['localnode']][0]
    cluster_id_remote = [ cluster_node['id'] for cluster_node in result if not cluster_node['localnode']][0]
    return cluster_id_local, cluster_id_remote


def get_vips():
    endpoint = f"/pools/{pool_name}/vips"
    ## GET
    result =  get(endpoint)
    return (result[0]['address'], result[0]['interface'], result[0]['remote_interface'][0]['interface'])


def cluster_bind_set():
    """
    True if set
    False if not set
    """
    endpoint = '/cluster/nodes'
    bind_node_address = '127.0.0.1'
    ## GET
    bind_node_address = get('/cluster/nodes')[0]['address']
    return not bool('127.0.0.1' in bind_node_address)


def create_vip():
    global action_message
    action_message = f"Sending create VIP request to: {node}"

    if not pool_name:
        sys_exit_with_timestamp('Error: Pool name missing')
    ######
    #nics = convert_comma_separated_to_list(vip_nics)
    ###### nics = list(vip_nics)
    nics = vip_nics
    if len(nics)==1:
        nics.append(nics[0])
    if len(nics)==2:
        nic_a, nic_b = nics
    else:
        sys_exit_with_timestamp('Error: --vip_nics expects one or two NICs')
    cluster_nodes_ids = get_cluster_nodes_ids()
    #cluster_ip_addresses = get_cluster_nodes_addresses()
    cluster = True if cluster_nodes_ids and len(cluster_nodes_ids) > 1 else False
    endpoint = f"/pools/{pool_name}/vips"
    if cluster:
        data = dict(name=vip_name,
                    address = vip_ip,
                    netmask = vip_mask,
                    interface = nic_a,
                    remote_interface = [ dict( node_id = cluster_nodes_ids[-1],
                                               interface = nic_b)])
    else: ## single node
        data = dict(name=vip_name,
                    address = vip_ip,
                    netmask = vip_mask,
                    interface = nic_a)
    ## P O S T
    post(endpoint,data)
    if error:
        sys_exit_with_timestamp(f"Error setting VIP: {vip_ip} with: {','.join(nics)} on: {pool_name}. {error}")

    print_with_timestamp(f"New VIP: {vip_ip} set, with: {','.join(nics)} on: {pool_name}")


def set_mirror_path():
    global action_message
    action_message = f"Sending mirror path setting request to: {node}"

    cluster_nodes_addresses = get_cluster_nodes_addresses()
    cluster_nodes_ids = get_cluster_nodes_ids()
    ## first cluster node must be same as node from args
    if cluster_nodes_addresses[0] != node:
        cluster_nodes_addresses[0], cluster_nodes_addresses[1] =  \
        cluster_nodes_addresses[1], cluster_nodes_addresses[0]
    interfaces_items = []
    for i, cluster_node_address in enumerate(cluster_nodes_addresses):
        interfaces_items.append(dict(interface=mirror_nics[i], node_id=cluster_nodes_ids[i]))
    data = dict(interfaces=interfaces_items)
    #### return_code = {}
    ## P O S T
    #### return_code = post('/cluster/remote-disks/paths',data)
    post('/cluster/remote-disks/paths',data)
    is_all_OK = False
    for _ in range(50):
        time.sleep(10)
        result = get('/cluster/remote-disks/paths')
        if result and len(result)>0:
            is_all_OK = all('OK' in interface['status'] for interface in result[0]['interfaces'])
        if is_all_OK:
            print()
            print_with_timestamp(f"Mirror path set to: {', '.join(mirror_nics)}")
            break
        else:
            print('.', end='')
    if not is_all_OK:
        print()
        sys_exit_with_timestamp(f"Error setting mirror path with: {', '.join(mirror_nics)}. {error}")


def get_ping_nodes():
    ping_nodes=[]
    endpoint = '/cluster/ping-nodes'
    ## GET
    ping_nodes = [ping_node['address'] for ping_node in get(endpoint)]
    if error:
        print_with_timestamp(f"Error getting ping nodes. {error}")
    return [] if error else ping_nodes


def set_ping_nodes():
    global action_message
    action_message = f"Sending ping node setting request to: {node}"

    current_ping_nodes = get_ping_nodes()

    if len(ping_nodes)<2:
        print_with_timestamp('Warning: One ping node provided. At least 2 ping nodes are recommended')
    for ping_node in ping_nodes:   
        if ping_node in current_ping_nodes:
            print_with_timestamp(f"Error: Ping node {ping_node} already set")
            continue
        ## as from up28 it is NOT required to keep ping in the same subnet as ring
        ## P O S T
        post('/cluster/ping-nodes', dict(address=ping_node))
        if ping_node in get_ping_nodes():
            print_with_timestamp(f"New ping node {ping_node} set")


def start_cluster():
    global action_message
    action_message = f"Sending cluster service start request to: {node}"

    started = False

    ## to-do  cluster_nodes_addresses = get_cluster_nodes_addresses()
    if not cluster_bind_set():
        sys_exit_with_timestamp(f"Cannot start cluster on {node}. Nodes are not bound yet")

    ## GET
    if is_cluster_started():
        print_with_timestamp(f"Cluster on {node} is already started")
        return

    ## P O S T
    print_with_timestamp('Cluster service starting ...')
    post('/cluster/start-cluster', dict(mode='cluster'))

    ## check start
    for _ in range(50):
        if is_cluster_started():
            print()
            print_with_timestamp('Cluster service started successfully')
            break
        print('.', end='')
        time.sleep(5)
    else:
        print()
        sys_exit_with_timestamp(f"Error: Cluster service start failed. {error if error else ''}")


def stop_cluster():
    global action_message
    action_message = f"Sending cluster service stop request to: {node}"

    stopped = False

    ## to-do  cluster_nodes_addresses = get_cluster_nodes_addresses()
    if not cluster_bind_set():
        sys_exit_with_timestamp(f"Cannot stop cluster on {node}. Nodes are not bound yet")

    ## GET
    if not is_cluster_started():
        print_with_timestamp(f"Cluster on {node} is already stopped")
        return

    ## P O S T
    print_with_timestamp('Cluster service stopping ...')
    post('/cluster/stop-cluster', dict(mode='cluster'))

    ## check stop
    for _ in range(50):
        if not is_cluster_started():
            print()
            print_with_timestamp('Cluster service stopped successfully')
            break
        print('.', end='')
        time.sleep(5)
    else:
        print()
        sys_exit_with_timestamp(f"Error: Cluster service stop failed. {error if error else ''}")



def move():
    global node
    global nodes
    global action_message
    action_message = f"Sending failover (move) request to: {node}"
    command_line_node = node
    if not all((is_cluster_configured,is_cluster_started)):
        sys_exit_with_timestamp(f"Error: Cluster not running on: {node}")
    nodes = get_cluster_nodes_addresses() ## nodes are now just both cluster nodes
    if len(nodes)<2:
        sys_exit_with_timestamp(f"Error: Cannot move. {node} is running as single node")
    cluster_pools_names = get_cluster_pools_names()
    if pool_name not in cluster_pools_names:
        print_with_timestamp(f"Pool: {pool_name} was not found")
        return

    active_node = passive_node = new_active_node = ''
    for node in nodes:
        if node not in command_line_node:
            wait_for_move_destination_node(node)
            #wait_for_node()
        ## GET
        pools = get('/pools')
        pool_names = [pool['name'] for pool in pools]
        
        if pool_name in pool_names:
            active_node = node
            passive_node = nodes[0 if nodes.index(node) else 1]   #
            display_delay('Move')
            print_with_timestamp(f"{pool_name} is moving from: {active_node} to: {passive_node}")
            ## wait ...
            wait_for_move_destination_node(passive_node)
            wait_for_all_cluster_resources_started()
            wait_for_zero_unmanaged_pools()
            data=dict(node_id = get_cluster_node_id(passive_node))
            endpoint = f"/cluster/resources/{pool_name}/move-resource"
            ## P O S T
            post(endpoint,data)
            if error:
                sys_exit_with_timestamp(f"Cannot move POOL: {pool_name}. Error: {error}")
            else:
                break
    new_active_node = ''
    for _ in range(120):    # wait for move completed with timeout
        print_with_timestamp('Moving in progress ...')
        time.sleep(1)
        for node in nodes:
            ## GET
            pools = get('/pools')
            if not pools:
                continue
            pool_names = [pool['name'] for pool in pools]
            if pool_name in pool_names:
                if node in active_node: # pool still not exported
                    continue
                else:
                    new_active_node = node
            if new_active_node:
                break
        if new_active_node:
            break
    if new_active_node == passive_node: ## after move (failover) passive node is active
        print_with_timestamp(f"{pool_name} is moved from: {active_node} to: {new_active_node}")
    else:
        sys_exit_with_timestamp(f"Cannot move pool {pool_name}. Error: {error}")


def network(nic_name, new_ip_addr, new_mask, new_gw, new_dns):
    global node    ## the node IP can be changed
    global action_message
    global api_timeout
    api_timeout = 10
    access_nic_changed = False
    action_message = f"Sending network setting request to: {node}"
    timeouted = False

    ## list_of_ip
    ## validate all IPs, exit if no valid IP found
    for ip in [new_ip_addr, new_mask, new_gw] + new_dns if new_dns else []:
        if ip:
            if not valid_ip(ip):
                sys_exit(f"IP address {new_ip_addr} is invalid")
    endpoint = f"/network/interfaces/{nic_name}"
    data = dict(configuration="static", address=new_ip_addr, netmask=new_mask)
    if new_gw or new_gw == '':
        data["gateway"]=new_gw if new_gw else None

    ## if new_ip_addr is missing, set gateway & DNS and return
    if new_ip_addr is None:
        if new_gw:
            set_default_gateway()
        if new_dns is not None:
            set_dns(new_dns)
        return
        #sys_exit( 'Error: Expected, but not specified --new_ip for {}'.format(nic_name))

    ## PUT
    put(endpoint,data)

    if not api_connection_test_passed():
        node = new_ip_addr  ## the node IP was changed
        access_nic_changed = True
        time.sleep(1)

    if access_nic_changed:
        print_with_timestamp(f"The acccess NIC {nic_name} changed to {new_ip_addr}")
    else:
        if get_interface_ip_addr(nic_name) == new_ip_addr:
            print_with_timestamp(f"New IP address {new_ip_addr} set to {nic_name}")
        else:
            print_with_timestamp(f"Error: New IP address {new_ip_addr} set to {nic_name} failed")

    ## set default gateway interface
    if new_gw:
        set_default_gateway()

    if new_dns is not None:
        set_dns(new_dns)


def create_bond(bond_type, bond_nics, new_gw, new_dns):
    global node    ## the node IP can be changed
    global nic_name
    global action_message
    action_message = f"Sending create bond request to: {node}"

    if len(bond_nics) <2:
        sys_exit_with_timestamp('Error: at least two NICs required')
    ip_addr = new_ip_addr if new_ip_addr else node
    endpoint='/network/interfaces'
    if 'active-backup' in bond_type.lower():
        data = dict(type = 'bonding',
                configuration = 'static',
                address = ip_addr,
                netmask = new_mask,
                slaves = bond_nics,
                bond_mode = bond_type.lower(),
                primary_interface = bond_nics[0],
                bond_primary_reselect = 'always')
    if 'balance-rr' in bond_type.lower():
        data = dict(type = 'bonding',
                configuration = 'static',
                address = ip_addr,
                netmask = new_mask,
                slaves = bond_nics,
                bond_mode = bond_type.lower(),
                bond_primary_reselect = 'always')
    if new_gw:
        data["gateway"]=new_gw
    ## P O S T
    post(endpoint,data)
    if error: #bond already exist
        print_with_timestamp(f"Error: cannot create bond with {','.join(bond_nics)} on {node}")
        return
    time.sleep(1)
    ##
    nic_name = get_nic_name_of_given_ip_address(ip_addr)  ## global nic_name
    if nic_name and ('bond' in nic_name):
        print_with_timestamp(f"{nic_name} created with IP: {new_ip_addr}")
    else:
        sys_exit_with_timestamp(f"Error: cannot create bond with {','.join(bond_nics)} on {node}")
    ## set default gateway interface
    if new_gw:
        set_default_gateway()
    ## set DNS
    if new_dns is not None:
        set_dns(new_dns)


def delete_bond(bond_name):
    global node    ## the node IP can be changed
    global action_message
    action_message = f"Sending delete bond request to: {node}"
    ## global nic_name
    node_id_220 = 0
    orginal_node_id = 1   ## just different init value than node_id_220


    bond_slaves = get_bond_slaves(bond_name) ## list
    if bond_slaves is  None or len(bond_slaves)<2:
        sys_exit_with_timestamp(f"Error : {bond_name} not found")

    first_nic_name, second_nic_name = sorted(bond_slaves)
    bond_ip_addr = get_interface_ip_addr(bond_name)
    bond_gw_ip_addr = get_interface_gw_ip_addr(bond_name)
    bond_netmask = get_interface_netmask(bond_name)
    orginal_node_id = node_id()

    endpoint = f"/network/interfaces/{bond_name}"
    delete(endpoint)
    if error:
        sys_exit_with_timestamp(f"Error, bond: {bond_name} cannot be deleted as it is used in cluster configuration")
    else:
        print_with_timestamp(f"Bond: {bond_name} deleted")
        if timeouted:
            node = new_ip_addr  ## the node IP was changed

    time.sleep(1)
    if node_id_220 == orginal_node_id:
        endpoint = f"/network/interfaces/{first_nic_name}"
        data = dict(configuration="static", address=bond_ip_addr, netmask=bond_netmask)
        if bond_gw_ip_addr or bond_gw_ip_addr == '':
            data["gateway"]= bond_gw_ip_addr if bond_gw_ip_addr else None
        ## PUT
        put(endpoint,data)
        if error:
            print_with_timestamp(f"Error: Cannot set gateway IP. {error}")
        time.sleep(1)
        ## set node IP address back to bond_ip_addr
        node = bond_ip_addr
        endpoint = f"/network/interfaces/{second_nic_name}"
        data = dict(configuration="static", address=increment_3rd_ip_subnet(bond_ip_addr), netmask=bond_netmask)
        ## PUT
        put(endpoint,data)

    ## set default gateway interface
    if bond_gw_ip_addr:
        nic_name = first_nic_name
        set_default_gateway()


def node_id():
    ## GET
    product = get('/product')
    version = product["header"] if product else "1.0"
    serial_number = get('/product')["serial_number"]
    server_name = get('/product')["server_name"]
    host_name = get('/product')["host_name"]
    #### interfaces = get('/network/interfaces')
    eth0_mac_address = get_mac_address_of_given_nic('eth0')
    return version + serial_number + server_name + host_name + eth0_mac_address


def bind_cluster(bind_ip_addr):
    global action_message
    action_message = f"Sending Cluster Nodes Bind request to: {node}"

    if cluster_bind_set():
        print_with_timestamp("Cluster bind was already set")
        print_with_timestamp(f"Cluster bound: {node}<=>{bind_ip_addr}")
        return

    ## P O S T
    endpoint = '/cluster/nodes'
    data = dict(address=bind_ip_addr, password=bind_node_password)
    result = None
    result = post(endpoint, data)

    ## GET and check 
    if cluster_bind_set():
        print_with_timestamp(f"Cluster bound: {node}<=>{bind_ip_addr}")
    else:
        sys_exit_with_timestamp(f"Error: cluster bind {node}<=>{bind_ip_addr} failed")


def disconnect_cluster(bind_ip_addr):
    global action_message
    action_message = f"Sending Cluster Nodes Disconnect request to: {node}"

    if not cluster_bind_set():
        print_with_timestamp("Disconnect failed")
        print_with_timestamp(f"Nodes: {node} and {bind_ip_addr} are NOT binded yet.")
        return

    ## DELETE/cluster/nodes/<node_id>
    node_id = get_cluster_node_id(node)
    bind_node_id = get_cluster_node_id(bind_ip_addr)
    endpoint = f'/cluster/nodes/{node_id}'
    delete(endpoint)
    endpoint = f'/cluster/nodes/{bind_node_id}'
    delete(endpoint)

    ## GET and check
    if not cluster_bind_set():
        print_with_timestamp(f"Nodes: {node} and {bind_ip_addr} are successfully disconnected.")
    else:
        sys_exit_with_timestamp("Disconnect failed")


def add_ring():
    global action_message
    action_message = f"Sending Add Ring request to: {node}"

    if not cluster_bind_set():
        print_with_timestamp('Cluster bind was not set yet')
        return

    rings = get_rings()
    number_of_rings = sum(1 for ring in rings if ring)
    if number_of_rings == 2 :
        print_with_timestamp('Cluster has already 2 rings')
        print_with_timestamp(f" First Ring: {rings[0][0]} {rings[0][1]}")
        print_with_timestamp(f"Second Ring: {rings[1][0]} {rings[1][1]}")
        return

    ##same code for "data" as in bing_cluster for "mirror_nics"
    cluster_nodes_addresses = get_cluster_nodes_addresses()
    cluster_nodes_ids = get_cluster_nodes_ids()
    ## first cluster node must be same as node from args
    if cluster_nodes_addresses[0] != node:
        cluster_nodes_addresses[0], cluster_nodes_addresses[1] =  \
        cluster_nodes_addresses[1], cluster_nodes_addresses[0]
    interfaces_items = []
    for i, cluster_node_address in enumerate(cluster_nodes_addresses):
        interfaces_items.append(dict(interface=ring_nics[i], node_id=cluster_nodes_ids[i]))
    data = dict(interfaces=interfaces_items)
    ## P O S T
    post('/cluster/rings', data)

    ## GET and check
    rings = get_rings()
    number_of_rings = sum(1 for ring in rings if ring)
    if number_of_rings == 2 :
        print_with_timestamp('The second cluster ring added successfully')
        print_with_timestamp(f" First Ring: {rings[0][0]} {rings[0][1]}")
        print_with_timestamp(f"Second Ring: {rings[1][0]} {rings[1][1]}")
    else:
        print_with_timestamp(f"Error: cluster add ring {ring_nics[0]}<=>{ring_nics[1]} failed")


def import_pool():
    '''
    '''
    global node
    global action_message
    pools_details = []

    def print_pools_available_for_import(pools_details):
        for pool_details in pools_details:
            print(f"\nPool available for IMPORT:\n  {pool_details['name']} Size: {bytes2human(pool_details['size'])} Status: {pool_details['health']}")
            for vdev in pool_details['vdevs']:
                vdev_name = vdev['name']
                vdev_name = 'single' if vdev_name.startswith('wwn-') else vdev_name
                print(f"    {vdev_name}")
                disk_name_to_replace = [ vdev_replacing['to_replace']['name'] for vdev_replacing in vdev['vdev_replacings']]
                for disk in vdev['disks']:
                    if disk['name'] in disk_name_to_replace:
                        continue
                    print(f"\t{disk['name']} {bytes2human(disk['size'])} Status: {disk['health']} SN: {disk['sn']}",end=' IOErors: ')
                    for stat in disk['iostats']:
                        print(f"{stat}: {disk['iostats'][stat]}",end=' ')
                    print()
                for vdev_replacing in vdev['vdev_replacings']:
                    print(f"\t{vdev_replacing['name']} Status: {vdev_replacing['health']}")
                    disk_to_replace = vdev_replacing['to_replace']
                    disk_replacing = vdev_replacing['replacement']
                    print(f"\t\t{disk_to_replace['name']} {bytes2human(disk_to_replace['size'])} (to-replace) SN: {disk_to_replace['sn']}")
                    print(f"\t\t{disk_replacing['name']} {bytes2human(disk_replacing['size'])} (replacing)  SN: {disk_replacing['sn']}")
        print()

    for node in nodes:
        action_message = f"Sending import pool request, Node: {node}, Pool: {pool_name}"
        pools_details = get('/pools/import')
        if pools_details:
            if pool_name:
                print_pools_available_for_import(pools_details)
                pool_id_list = [pool['id'] for pool in pools_details if pool_name in pool['name']]
                if pool_id_list:
                    pool_id = pool_id_list[0]
                else:
                    sys_exit_with_timestamp(f"Pool: {pool_name} is NOT available for import. Node: {node}")
                # exit if "--force" is missing if one of options provided: recovery_import or ignore_missing_write_log or ignore_unfinished_resilver
                if (recovery_import or ignore_missing_write_log or ignore_unfinished_resilver) and not force:
                    options_names = dict( recovery_import               = recovery_import,
                                          ignore_missing_write_log      = ignore_missing_write_log,
                                          ignore_unfinished_resilver    = ignore_unfinished_resilver)
                    options_names = ', '.join(option_name for option_name in options_names if options_names[option_name])
                    sys_exit_with_timestamp(f"{options_names} option requires --force option. Node: {node}")

                data = dict(id=pool_id, name=pool_name, force=force, recovery_import=recovery_import,
                        omit_missing=ignore_missing_write_log, ignore_unfinished_resilver=ignore_unfinished_resilver)
                result=post('/pools/import', data)
                if result and result['error']:
                    print_with_timestamp(f"{result['error']}. Node: {node}")
                if check_given_pool_name_in_current_node(pool_name):
                    print_with_timestamp(f"Pool: {pool_name} was imported on node: {node}")
                else:
                    print_with_timestamp(f"Pool: {pool_name} was NOT imported on node: {node}")
            else:
                print_with_timestamp(f"Searching for pools available for import. Node: {node}")
                print_pools_available_for_import(pools_details)
        else:
            sys_exit_with_timestamp(f"No pools available for import. Node: {node}")


def activate():
    ''' Online activation only
    '''
    global node
    global action_message
    for node in nodes:
        action_message = f"Sending Activation request, node: {node}"
        if online:
            post('/product/activation/activate-product')
            if error:
                print_with_timestamp(f"Error: Product activation failed. Node: {node}")
            else:
                print_with_timestamp(f"Product successfully activated. Node: {node}")
        else:
            print_with_timestamp(f"Error: Offline activation not implemented yet. Please use --online option. Node: {node}")


def read_report_data(endpoint, expected_type, *, api_version='auto'):
    data = get(endpoint, api_version=api_version)
    if error != '' or not isinstance(data, expected_type):
        sys_exit_with_timestamp(f'Error: Could not read {endpoint} from {node}: {error or "unexpected response"}')
    return data


def read_snapshot_report(endpoint, resource):
    data = read_report_data(f'{endpoint}/snapshots?page=0&per_page=0&sort_by=name&order=asc', dict)
    entries = data.get('entries')
    if not isinstance(entries, list):
        sys_exit_with_timestamp(f'Error: Unexpected snapshot list for {resource} on {node}')
    snapshots = []
    for entry in entries if all_snapshots else entries[-1:]:
        properties = {}
        for field in ('referenced', 'written'):
            value = snapshot_property(entry, field)
            properties[f'{field}_bytes'] = int(value) if str(value).isdigit() else None
        snapshots.append({'name': f'{resource}@{entry["name"]}', 'creation': snapshot_property(entry, 'creation'),
                          **properties})
    return snapshots


def json_node_reports(include_info=False):
    global node, action_message
    reports = []
    for node in nodes:
        action_message = f'Reading setup details from: {node}' if include_info else f'Listing snapshots from: {node}'
        product = read_report_data('/product', dict)
        report = {'node': node, 'host_name': product.get('host_name'), 'snapshots': []}
        if include_info:
            report['server_name'] = product.get('server_name')
            report['software_version'] = product.get('header') or product.get('version_name')
            report['serial_number'] = product.get('serial_number')
            capacity = product.get('storage_capacity')
            report['licensed_storage_bytes'] = None if capacity == -1 else capacity
            report['time'] = read_report_data('/time', dict)
            report['dns'] = read_report_data('/network/dns', dict).get('servers', [])
            report['default_gateway'] = read_report_data('/network/default-gateway', dict)
            nic_fields = ('name', 'model', 'speed', 'mac_address', 'type', 'address', 'netmask',
                          'gateway', 'duplex', 'negotiated_speed')
            report['interfaces'] = [{key: nic.get(key) for key in nic_fields}
                                    for nic in read_report_data('/network/interfaces', list)]
            report['pools'] = []

        for pool in read_report_data('/pools', list):
            pool_name = pool['name']
            pool_path = f'/pools/{quote(pool_name, safe="")}'
            pool_report = {key: pool.get(key) for key in ('name', 'size', 'available', 'health', 'iostats')}
            for collection, label, fields in (
                ('nas-volumes', 'datasets', ('name', 'full_name', 'recordsize', 'sync', 'compression', 'dedup', 'origin')),
                ('volumes', 'zvols', ('name', 'full_name', 'volsize', 'used', 'available', 'volblocksize',
                                     'sync', 'compressratio', 'dedup', 'origin')),
            ):
                if not include_info and ((label == 'datasets' and all_zvol_snapshots)
                                         or (label == 'zvols' and all_dataset_snapshots)):
                    continue
                volume_path = f'{pool_path}/{collection}'
                volumes = read_report_data(volume_path, list)
                if include_info:
                    pool_report[label] = [{field: volume.get(field) for field in fields} for volume in volumes]
                for volume in volumes:
                    name = volume['name']
                    endpoint = f'{volume_path}/{quote(name, safe="")}'
                    report['snapshots'].extend(read_snapshot_report(endpoint, f'{pool_name}/{name}'))
            if include_info:
                report['pools'].append(pool_report)
        reports.append(report)
    return reports


def info():
    ''' Time, Version, Serial number, Licence, Host name, DNS, GW, NICs, Pools
    '''
    global node
    global action_message

    for node in nodes:
        ## GET
        action_message = f"Reading setup details from: {node}"
        product_dict = get('/product')
        version = product_dict.get("header") if product_dict.get("header") else product_dict.get("version_name")
        serial_number = product_dict["serial_number"]
        serial_number = f"{serial_number} TRIAL" if serial_number.startswith('T') else serial_number
        storage_capacity = product_dict["storage_capacity"]     ## -1  means Unlimited
        storage_capacity = int(storage_capacity/pow(1024,4)) if storage_capacity > -1 else "Unlimited"
        server_name = product_dict["server_name"]
        host_name = product_dict["host_name"]
        current_system_time = get('/time')["timestamp"]
        system_time = datetime.datetime.fromtimestamp(current_system_time).strftime('%Y-%m-%d %H:%M:%S')
        time_zone = get('/time')["timezone"]
        ntp_status = get('/time')["daemon"]
        ntp_status = 'Yes' if ntp_status else 'No'
        product_key, = get('/licenses/product').keys()
        dns = get('/network/dns')["servers"]
        default_gateway = get('/network/default-gateway')["interface"]
        key_name={"strg":"Storage extension key",
                  "ha_rd":"Advanced HA Metro Cluster",
                  "ha_aa":"Standard HA Cluster"}

        extensions = get('/licenses/extensions') if not serial_number.startswith('T') else {}
        print_out_licence_keys = []
        for lic_key in extensions.keys():
            licence_type = key_name[ extensions[lic_key]['type']]
            licence_storage =  extensions[lic_key]['value']
            licence_storage = '' if licence_storage in 'None' else f" {licence_storage} TB"
            licence_description = '{:>30}:'.format( licence_type + licence_storage)
            print_out_licence_keys.append(f"{licence_description}\t{lic_key}")
        print_out_licence_keys.sort(reverse=True)

        print()
        print('{:>30}:\t{}'.format("NODE", node))
        print('{:>30}:\t{}'.format("System time",system_time))
        print('{:>30}:\t{}'.format("Time zone",time_zone))
        print('{:>30}:\t{}'.format("Time from NTP",ntp_status))
        print('{:>30}:\t{}'.format("Software version",version))
        print('{:>30}:\t{}'.format("Serial number",serial_number))
        print('{:>30}:\t{} TB'.format("Licensed storage capacity",storage_capacity))
        print('{:>30}:\t{}'.format("Product key", product_key))

        for key in print_out_licence_keys :
            print(key)

        print('{:>30}:\t{}'.format("Server name",server_name))
        print('{:>30}:\t{}'.format("Host name",host_name))
        print('{:>30}:\t{}'.format("DNS",', '.join([str(ip_addr) for ip_addr in dns])))
        print('{:>30}:\t{}'.format("Default gateway",default_gateway))

        ## PRINT NICs DETAILS
        header = ( 'name', 'model', 'Gbit/s', 'mac')
        fields = ( 'name', 'model', 'speed',  'mac_address')
        print_interfaces_details(header,fields)
        header = ('name', 'type', 'address', 'netmask', 'gateway', 'duplex', 'negotiated_Gbit/s' )
        fields = ('name', 'type', 'address', 'netmask', 'gateway', 'duplex', 'negotiated_speed')
        print_interfaces_details(header,fields)

        ## PRINT POOLs DETAILS
        header = ('name', 'size_TiB', 'available_TiB', 'health', 'io-error-stats' )
        fields = ('name', 'size',     'available',     'health', 'iostats' )
        print_pools_details(header,fields)

        ## PRINT DATASETs DETAILS
        header= ('nas_volume', 'recordsize', 'sync', 'compression', 'dedup')
        fields= ('full_name', 'recordsize', 'sync', 'compression', 'dedup')
        print_nas_volumes_details(header,fields)

        ## PRINT ZVOLs DETAILS
        header= ('san_volume',    'size', 'used', 'available',        'block', 'sync', 'compressratio', 'dedup' )
        fields= ('full_name', 'volsize', 'used', 'available', 'volblocksize', 'sync', 'compressratio', 'dedup' )
        print_volumes_details(header,fields)

        ## PRINT DATASETs (NAS) SNAPs DETAILS
        if all_snapshots:
            header= ('snapshot_(nas_volume)', 'referenced', 'written', 'age')
        else:
            header= ('the_most_recent_snapshot_(nas_volume)', 'referenced', 'written', 'age')
        fields= ('name', 'referenced', 'written', 'age')
        print_nas_snapshots_details(header,fields)

        ## PRINT ZVOLs (SAN) SNAPs DETAILS
        if all_snapshots:
            header= ('snapshot_(san_volume)', 'referenced', 'written', 'age')
        else:
            header= ('the_most_recent_snapshot_(san_volume)', 'referenced', 'written', 'age')
        fields= ('name', 'referenced', 'written', 'age')
        print_san_snapshots_details(header,fields)


def download_logs():
    output_directory = os.path.abspath(directory or '.')
    if not os.path.isdir(output_directory):
        sys_exit_with_timestamp(f'Error: Download directory does not exist: {output_directory}')

    destination = output_directory if directory else f'the current directory ({output_directory})'
    print(f'{time_stamp()}  Starting log download to {destination}. Please wait.', flush=True)

    response = post('/system/logs/download-logs', stream=True, api_version='v4')
    if error or not response:
        sys_exit_with_timestamp(f'Error: Could not download logs from {node}: {error or "no response"}')

    temporary_path = None
    try:
        with response:
            chunks = response.iter_content(chunk_size=1024 * 1024)
            prefix = bytearray()
            for chunk in chunks:
                prefix.extend(chunk)
                if len(prefix) >= 512:
                    break
            formats = (
                (b'BZh', '.tar.bz2'),
                (b'\x1f\x8b', '.tar.gz'),
                (b'\xfd7zXZ\x00', '.tar.xz'),
                (b'PK\x03\x04', '.zip'),
                (b'PK\x05\x06', '.zip'),
            )
            extension = next((suffix for magic, suffix in formats if prefix.startswith(magic)), None)
            if extension is None:
                if prefix[257:262] != b'ustar':
                    raise ValueError('unexpected or empty log archive')
                extension = '.tar'

            stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
            with tempfile.NamedTemporaryFile(dir=output_directory, prefix=f'jdss-logs-{node}-{stamp}-',
                                             suffix='.part', delete=False) as output:
                temporary_path = output.name
                output.write(prefix)
                for chunk in chunks:
                    output.write(chunk)
            archive_path = os.path.splitext(temporary_path)[0] + extension
            os.replace(temporary_path, archive_path)
            temporary_path = None
    except (OSError, ValueError, requests.exceptions.RequestException) as exc:
        sys_exit_with_timestamp(f'Error: Could not save logs from {node}: {exc}')
    finally:
        if temporary_path is not None:
            os.unlink(temporary_path)

    print_with_timestamp(f'Logs from {node} saved to {archive_path}')


def restore_settings():
    source = os.path.abspath(settings_file)
    if not source.lower().endswith('.cnf') or not os.path.isfile(source):
        sys_exit_with_timestamp(f'Error: Expected an existing .cnf backup file: {source}')

    remote_name = f'settings_restore_{uuid4().hex}.cnf'
    try:
        with open(source, 'rb') as backup:
            if not os.fstat(backup.fileno()).st_size:
                sys_exit_with_timestamp(f'Error: Settings backup is empty: {source}')
            post('/settings/upload', files={'file': (remote_name, backup, 'application/octet-stream')})
    except OSError as exc:
        sys_exit_with_timestamp(f'Error: Could not read settings backup {source}: {exc}')
    if error != '':
        sys_exit_with_timestamp(f'Error: Could not upload settings to {node}: {error or "no response"}')

    scope = {'system': settings_scope in ('system', 'both'), 'storage': settings_scope in ('storage', 'both')}
    post(f'/settings/{remote_name}/restore', scope)
    if error != '':
        sys_exit_with_timestamp(f'Error: Could not restore {settings_scope} settings on {node}: {error or "no response"}')
    print_with_timestamp(f'Restore request accepted on {node} for scope {settings_scope}. Uploaded backup: {remote_name}')


def download_settings():
    ''' Download system settings and save into file in provided directory
    '''
    global node
    global action_message

    for node in nodes:
        action_message = f"Downloading settings from node: {node}"
        endpoint = '/settings/save'
        data = dict(system=True, storage=True)
        settings_file_name = post(endpoint,data)
        host_name = get_host_name()
        endpoint = '/settings/{}'.format(settings_file_name)
        # download settings
        content = get(endpoint)
        # delete just generated settings
        if not keep_settings:
            delete(endpoint)
        settings_file_name = '{}_{}'.format(host_name,settings_file_name)
        settings_file_name = os.path.join(directory,settings_file_name)
        with open(settings_file_name,'wb') as settings_file:
            settings_file.write(content)
            print_with_timestamp(f"Settings from node: {node} saved into: {settings_file_name}")


def list_snapshots():
    ''' Pools
    '''
    global node
    global action_message

    for node in nodes:
        ## GET
        snap_range_txt = 'dataset ' if all_dataset_snapshots else 'zvol ' if all_zvol_snapshots else 'all ' if all_snapshots else ''
        action_message = f"Listing {snap_range_txt}snapshots from: {node}"
        host_name = get('/product')["host_name"]
        print(f"{'Host name':>30}:\t{host_name}")

        ## PRINT DATASETs (NAS) SNAPs DETAILS
        if all_snapshots:
            header= ('snapshot_(nas_volume)', 'referenced','written','age')
        else:
            header= ('the_most_recent_snapshot_(nas_volume)', 'referenced','written','age')
        fields= ('name', 'referenced','written','age')
        if not all_zvol_snapshots:
            print_nas_snapshots_details(header,fields)

        ## PRINT ZVOLs (SAN) SNAPs DETAILS
        if all_snapshots:
            header= ('snapshot_(san_volume)', 'referenced','written','age')
        else:
            header= ('the_most_recent_snapshot_(san_volume)', 'referenced','written','age')
        fields= ('name', 'referenced','written','age')
        if not all_dataset_snapshots:
            print_san_snapshots_details(header,fields)


def get_pool_details(node, pool_name):
    pools = get('/pools')
    data_groups_vdevs = [
        vdev["name"] for pool in pools if pool["name"] in pool_name
                        for vdev in pool["vdevs"] if vdev["name"] not in ("logs","cache","spares")
        ]
    data_groups_disks = [
        disk["name"] for pool in pools if pool["name"] in pool_name
                        for vdev in pool["vdevs"] if vdev["name"] not in ("logs","cache","spares")
                            for disk in vdev["disks"]
        ]
    data_groups_type = data_groups_vdevs[0].split("-")[0]
    vdevs_num = len( data_groups_vdevs )
    disks_num = len( data_groups_disks )
    vdev_disks_num = int(disks_num / vdevs_num)
    return vdevs_num, data_groups_type, vdev_disks_num


def check_given_pool_name_in_current_node(pool_name):
    global node
    pools = None
    pools = get('/pools')
    if pools:
        pools_names = [ pool['name'] for pool in pools]
        if pool_name in pools_names:
            return True
    return False


def check_given_pool_name(ignore_error=None):
    ''' If given pool_name exist:
            return True
        If given pool_name does not exist:
            exit with Error     '''
    global node
    for node in nodes:
        pools = None
        pools = get('/pools')
        if pools:
            pools_names = [ pool['name'] for pool in pools]
            if pool_name in pools_names:
                return True
        else:
            if ignore_error is None:
                sys_exit_with_timestamp(f"Error: {pool_name} does not exist on node: {node}")
            return False


def check_given_volume_name(ignore_error=None):
    ''' If given volume_name exist, return volume type:
            dataset (NAS-vol)
            volume (SAN-zvol)
        If given volume_name does not exist:
            sys.exit with Error     '''
    global node
    for node in nodes:
        ## GET /pools/<pool_name>/nas-volumes
        datasets = get(f"/pools/{pool_name}/nas-volumes")
        if datasets:
            datasets_names = [dataset['name'] for dataset in datasets]
            if volume_name in datasets_names:
                return 'dataset'
        ## GET /pools/<pool_name>/volumes
        volumes = get(f"/pools/{pool_name}/volumes")
        if volumes:
            volumes_names = [volume['name'] for volume in volumes]
            if volume_name in volumes_names:
                return 'volume'
        if ignore_error is None:
            sys_exit_with_timestamp(f"Error: {volume_name} does not exist on {pool_name} Node: {node}")
        else:
            return None


def jbods_listing(jbods):
    available_disks = count_available_disks(jbods)
    jbod = []
    if available_disks :
        for j,jbod in enumerate(jbods):
            print(f"\tjbod-{j}\n\t{line_separator}")
            if jbod :
                for d,disk in enumerate(jbod):
                    print("\t{:2d} {}\t{} GB\t{}\t{}".format(
                        d,disk[1],disk[0]/1024/1024/1024,disk[3], disk[2]))
        msg = f"\n\tTotal: {available_disks} available disks found"
    else:
        msg = "JBOD is empty. Please choose the JBOD number in order to read disks."
    return msg


def read_jbod(n):  #### to-do unused arg
    """
    read unused disks serial numbers in given JBOD n= 0,1,2,...
    """
    jbod = []
    global metro
    metro = False
    unused_disks = get('/disks/unused')
    for disk in unused_disks:
        if disk['origin'] in "iscsi":
            disk['origin'] = "remote"
            metro = True
        jbod.append((disk['size'],disk['name'],disk['id'],disk['origin']))
    return jbod


def zip_n(n, *iterables):
    ''' zip_n zips with given number of items a time
        (the orginal zip function take single item a time only)
    '''
    iterators = [iter(it) for it in iterables]
    while True:
        chunk = []
        for iterator in iterators:
            try:
                for _ in range(n):
                    chunk.append(next(iterator))
            except StopIteration:
                return
        yield tuple(chunk)


def create_pool(pool_name,vdev_type,jbods):

    if pool_name in get_pools_names():
        sys_exit_with_timestamp(f"Error: {pool_name} already exist on node {node}")

    vdev_type = vdev_type.replace('single','')
    print_with_timestamp("Creating pool. Please wait ...")

    ## CREATE
    endpoint = '/pools'
    data = dict(name = pool_name, vdevs = [dict(type=vdev_type, disks=vdev_disks) for vdev_disks in zip_n(number_of_disks_in_jbod, *jbods)])
    ## P O S T
    post(endpoint,data)

    for _ in range(10):
        if check_given_pool_name(ignore_error=True):
            print_with_timestamp(f"New storage pool: {pool_name} created")
            break
        #else:
        time.sleep(10)
    else:
        sys_exit_with_timestamp(f"Error: Cannot create {pool_name}")


def add_read_cache_disk(pool_name,disk_wwn):
    if pool_name not in get_pools_names():
        sys_exit_with_timestamp(f"Error: {pool_name} not present on node {node}")

    vdev_type = 'cache'
    print_with_timestamp("Adding read cache. Please wait ...")

    # POST/pools/<string:poolname>/vdevs
    endpoint = f'/pools/{pool_name}/vdevs'
    data = dict(name = pool_name, vdevs = [dict(type=vdev_type, disks=[disk_wwn])])
    ## P O S T
    ret =post(endpoint,data)
    if ret == '' and error == 0:
        print_with_timestamp(f"New read cache disk addded to pool: {pool_name}")
    else:
        print_with_timestamp(f"Error while adding cache disk to pool: {pool_name}")


def create_volume(vol_type):
    global sync
    ## P O S T
    quota_text, reservation_text = ('','')
    if vol_type == 'volume':
        endpoint = f"/pools/{pool_name}/volumes"
        sync = sync if sync else 'always'      # set default sync for zvol
        data = dict(name=volume_name, sparse=sparse, size=size, blocksize=blocksize, properties=properties)
        post(endpoint,data)

    if vol_type == 'dataset':
        endpoint = f"/pools/{pool_name}/nas-volumes"
        sync = sync if sync else 'standard'    # set default sync for dataset
        data = dict(name=volume_name, recordsize=int(recordsize), sync=sync, logbias=logbias, compression=compression, dedup=dedup, quota=quota, reservation=reservation)
        ## P O S T
        post(endpoint,data)
        quota_text = "Quota set to: {}, ".format(bytes2human(quota) if quota else '') if quota else ''
        reservation_text = "Reservation set to: {}.".format(bytes2human(reservation) if reservation else '') if reservation else ''
    if error:
        print_with_timestamp(f"Error: {error}")
    else:
        print_with_timestamp(f"{pool_name}/{volume_name}: Write cache logging (sync) set to: {sync}. {quota_text}{reservation_text}")


def destroy_test_pool(pool_name):

    if 'TEST' not in pool_name:
        sys_exit_with_timestamp(f"Error: The destroy_test_pool function deletes a pool, requiring the word 'TEST' to be part of the pool name.")

    if pool_name not in get_pools_names():
        sys_exit_with_timestamp(f"Error: {pool_name} not found on node {node}")

    ## DELETE
    endpoint = f"/pools/{pool_name}"
    delete(endpoint)

    for _ in range(10):
        if not check_given_pool_name(ignore_error=True):
            print_with_timestamp(f"The test pool: {pool_name} has been deleted")
            break
        #else:
        time.sleep(10)
    else:
        sys_exit_with_timestamp(f"Error: Cannot delete {pool_name}")


def modify_volume(vol_type):
    global action_message
    action_message = f"Sending modify volume request to: {node}"
    print_with_timestamp(action_message)
    quota_text, reservation_text = ('','')
    ## PUT /pools/<string:poolname>/volumes/<string:volumename>/properties
    if vol_type == 'volume':
        endpoint = f"/pools/{pool_name}/volumes/{volume_name}/properties"
        data=dict(property_name='sync',property_value=sync)
        if new_size:
            current_size = get_san_volume_size()
            #print(new_size,current_size)
            if int(new_size) < int(current_size):
                print_with_timestamp(f"Error: {pool_name}/{volume_name} Provided new size: \
                        {bytes2human(new_size)} is smaller then current size:{bytes2human(current_size)}")
                return
            if int(new_size) == int(current_size):
                print_with_timestamp(f"Error: {pool_name}/{volume_name} Provided new size: \
                        {bytes2human(new_size)} is euqal to current size:{bytes2human(current_size)}")
                return
            if int(new_size) > 2* int(current_size):
                print_with_timestamp(f"Error: {pool_name}/{volume_name} Provided new size: \
                        {bytes2human(new_size)} cannot be bigger than double of current size:{bytes2human(current_size)}")
                return
            data=dict(property_name='volsize',property_value=new_size)
        result=put(endpoint,data)
    if vol_type == 'dataset':
        endpoint = f"/pools/{pool_name}/nas-volumes/{volume_name}"
        data=dict(sync=sync, quota=quota, reservation=reservation)
        result = put(endpoint,data)
        quota_text = "Quota set to: {}, ".format(bytes2human(quota) if quota else '') if quota else ''
        reservation_text = "Reservation set to: {}.".format(bytes2human(reservation) if reservation else '') if reservation else ''
    if result and (result['error'] is None):
        if new_size:
            print_with_timestamp(f"{pool_name}/{volume_name}: New volume size set to: {bytes2human(new_size)}")
        else:
            print_with_timestamp(f"{pool_name}/{volume_name}: Write cache logging (sync) set to: {sync}. {quota_text}{reservation_text}")
    else:
        print_with_timestamp(f"Error: {pool_name}/{volume_name} Modify volume request failed")


def enable_smb_nfs():
    for service in storage_type:
        endpoint = f"/services/{service.lower()}"
        enabled = get(endpoint)['enabled']
        if not enabled:
            put(endpoint,dict(enabled=True))


def create_storage_resource():
    global node
    global volume_name
    global target_name
    global auto_target_name ## used by function create_target()
    global share_name
    global quantity
    global action_message
    action_message = f"Sending create storage resource request to: {node}"
    initialize_pool_based_consecutive_number_generator()
    ####
    active_node = get_active_cluster_node_address_of_given_pool(pool_name)

    if not active_node:
        sys_exit_with_timestamp(f"Error: {pool_name} does not exist on node: {node}")
    else:
        node = active_node

    generate_automatic_volume_name = ( volume_name == 'auto' )
    generate_automatic_target_name = ( target_name == 'auto' )
    generate_automatic_share_name  = ( share_name  == 'auto' )
    ##
    while quantity:
        _zvols_per_target = zvols_per_target
        while _zvols_per_target:
            ## ISCSI
            if 'ISCSI' in storage_type:
                _target_name,_volume_name = generate_iscsi_target_and_volume_name(pool_name)
                if generate_automatic_target_name:
                    target_name = _target_name
                else:
                    ## create target with provided target name
                    target_name = f"iqn.{time.strftime('%Y-%m')}:{target_name}"
                    ## modify target name with provided cluster name
                    if cluster_name:
                        ## iqn.yyyy.mm: included
                        if re.match('iqn.[0-9]{4}-[0-9]{2}:', target_name):
                            split = target_name.split(':',1)
                            split[1] = split[1].replace(':','.')
                            split.insert(1, f":{cluster_name}.")
                            target_name = ''.join(split)
                        else:
                            ## iqn.yyyy.mm: NOT included
                            target_name = f"iqn.{time.strftime('%Y-%m')}:{cluster_name}.{target_name}"
                if generate_automatic_volume_name:
                    volume_name = _volume_name
            ## NAS
            if ('SMB' in storage_type) or ('NFS' in storage_type):
                _share_name,_volume_name = generate_share_and_volume_name(pool_name)
                if generate_automatic_share_name:
                    share_name = _share_name
                else:
                    ## modify share name with provided cluster name
                    if cluster_name:
                        share_name = f"{cluster_name.lower()}-{share_name.lower()}"
                if generate_automatic_volume_name:
                    volume_name = _volume_name

            # ignore given quantity if share name or volume name provided in command line
            if not (generate_automatic_volume_name and
                    generate_automatic_share_name):
                quantity = 1

            ## volume or dataset
            create_volume(storage_volume_type)
            if 'ISCSI' in storage_type:
                ## target name must be lower case
                auto_target_name = target_name.lower()
                if _zvols_per_target == zvols_per_target:
                    create_target(ignore_error=True)
                ## attach
                attach_volume_to_target(ignore_error=True)
            if 'SMB' in storage_type or 'NFS' in storage_type:
                create_share()
                enable_smb_nfs()
            _zvols_per_target -= 1
        quantity -= 1


def create_snapshot(vol_type, ignore_error=None, *, name=None):
    global node
    snapshot = auto_snap_name if name is None else name
    collection, name_key = ('nas-volumes', 'name') if vol_type == 'dataset' else ('volumes', 'snapshot_name')
    pool = quote(pool_name, safe='')
    resource = quote(volume_name, safe='')
    endpoint = f'/pools/{pool}/{collection}/{resource}/snapshots'

    for node in nodes:
        post(endpoint, {name_key: snapshot})
        if error:
            if ignore_error is None:
                sys_exit_with_timestamp(f'Error: Could not create snapshot {pool_name}/{volume_name}@{snapshot}: {error}')
        elif name is None:
            print_with_timestamp(f"Snapshot of {pool_name}/{volume_name} has been successfully created")
        else:
            print_with_timestamp(f'Created snapshot {pool_name}/{volume_name}@{snapshot}')


def create_clone(vol_type, ignore_error=None):
    global node
    for node in nodes:
        global clone_name
        ## dataset(vol) clone and volume(zvol) clone names can be the same as belong to different resources
        ## Create clone of NAS vol = dataset
        if vol_type == 'dataset':
            endpoint = f"/pools/{pool_name}/nas-volumes/{volume_name}/snapshots/{auto_snap_name}/clones"
            ## vol
            clone_name = volume_name + time_stamp_clone_syntax() + auto_vol_clone_name
            data = dict(name=clone_name, primarycache=primarycache, secondarycache=secondarycache)
        ## Create clone of SAN zvol = volume
        if vol_type == 'volume':
            endpoint = f"/pools/{pool_name}/volumes/{volume_name}/clone"
            clone_name = volume_name + time_stamp_clone_syntax() + auto_zvol_clone_name
            data = dict(name=clone_name, snapshot=auto_snap_name, properties=properties)


        ## P O S T
        post(endpoint, data)
        print_with_timestamp(f"Clone of {pool_name}/{volume_name}/{auto_snap_name} has been successfully created")
        if error:
            if ignore_error is None:
                sys_exit_with_timestamp(f"Error: Clone: {clone_name} creation on node: {node} failed")


def delete_snapshot_and_clone(vol_type, ignore_error=None):
    global node
    for node in nodes:
        ## Delete snapshot. It auto-deletes clone and share of NAS vol
        if vol_type == 'dataset':
            endpoint = f"/pools/{pool_name}/nas-volumes/{volume_name}/snapshots/{auto_snap_name}"
            delete(endpoint)
            if error:
                print_with_timestamp(f"Snapshot delete error: {auto_snap_name} does not exist on node: {node}")
            else:
                print_with_timestamp(f"Share, clone and snapshot of {pool_name}/{volume_name} have been successfully deleted")
            print()
        ## Delete snapshot and clone of SAN zvol (using recursively options)
        if vol_type == 'volume':
            endpoint = f"/pools/{pool_name}/volumes/{volume_name}/snapshots/{auto_snap_name}"
            data = dict(recursively_children=True, recursively_dependents=True, force_umount=True)
            delete(endpoint,data)
            if error:
                print_with_timestamp(f"Snapshot delete error: {auto_snap_name} does not exist on node: {node}")
            else:
                print_with_timestamp(f"Clone and snapshot of {pool_name}/{volume_name} have been successfully deleted")
            print()


def create_clone_of_existing_snapshot(vol_type, ignore_error=None):
    global node
    for node in nodes:
        global clone_name
        ## dataset(vol) clone and volume(zvol) clone names can be the same as belong to different resources
        ## Create clone of NAS vol = dataset
        if vol_type == 'dataset':
            endpoint = f"/pools/{pool_name}/nas-volumes/{volume_name}/snapshots/{snapshot_name}/clones"
            ## vol
            clone_name = 'Clone_of_' + volume_name + '_' + snapshot_name
            data = dict(name=clone_name, snapshot=snapshot_name)
        ## Create clone of SAN zvol = volume
        if vol_type == 'volume':
            endpoint = f"/pools/{pool_name}/volumes/{volume_name}/clone"
            ## zvol
            clone_name = 'Clone_of_' + volume_name + '_' + snapshot_name
            data = dict(name=clone_name, snapshot=snapshot_name)

        ## P O S T
        post(endpoint,data)
        print_with_timestamp(f"Clone of {pool_name}/{volume_name}/{snapshot_name} has been successfully created")
        if error:
            if ignore_error is None:
                sys_exit_with_timestamp(f"Error: Clone: {clone_name} creation on node: {node} failed")


def delete_clone_existing_snapshot(vol_type, ignore_error=None):
    global node
    for node in nodes:
        ## Delete existing clone and share of NAS vol
        if vol_type == 'dataset':
            clone_name = 'Clone_of_' + volume_name + '_' + snapshot_name
            endpoint = f"/pools/{pool_name}/nas-volumes/{volume_name}/snapshots/{snapshot_name}/clones/{vol_clone_name}"
            data = dict(name=clone_name)
            delete(endpoint,data)
            if error:
                print_with_timestamp(f"Clone delete error: {clone_name} does not exist on node: {node}")
            else:
                print_with_timestamp(f"Share and clone of {pool_name}/{volume_name}/{snapshot_name} have been successfully deleted")
            print()
        ## Delete existing clone of SAN zvol
        if vol_type == 'volume':
            clone_name = 'Clone_of_' + volume_name + '_' + snapshot_name
            endpoint = f"/pools/{pool_name}/volumes/{volume_name}/snapshots/{snapshot_name}/clones/{clone_name}"
            data = dict(name=clone_name)
            delete(endpoint,data)
            if error:
                print_with_timestamp(f"Clone delete error: {clone_name} does not exist on node: {node}")
            else:
                print_with_timestamp(f"Clone of {pool_name}/{volume_name}/{snapshot_name} has been successfully deleted")
            print()


def create_target(ignore_error=None):
    global node
    for node in nodes:

        targets = get(f"/pools/{pool_name}/san/iscsi/targets")
        if targets and target_name in [target['name']for target in targets]:
            print_with_timestamp(f"Info: Target: {auto_target_name} already exist on node: {node}")

        else:
            endpoint = f"/pools/{pool_name}/san/iscsi/targets"
            ## Auto-Target-Name
            data = dict(name=auto_target_name)

            ## P O S T
            target_object = post(endpoint, data)
            if error:
                if ignore_error is None:
                    sys_exit_with_timestamp(f"Error: Target: {auto_target_name} creation on node: {node} failed")
                else:
                    print_with_timestamp(f"Error: Target: {auto_target_name} creation on node: {node} failed")


def attach_volume_to_target(ignore_error=None):
    global node
    for node in nodes:
        endpoint = f"/pools/{pool_name}/san/iscsi/targets/{auto_target_name}/luns"
        data = dict(name=volume_name, mode='wt', device_handler='vdisk_blockio')
        ## P O S T
        post(endpoint,data)
        if error:
            if ignore_error is None:
                sys_exit_with_timestamp(f"Error: Cannot attach target: {auto_target_name} to {volume_name} on node: {node}")

        print_with_timestamp(f"Volume: {pool_name}/{volume_name} has been successfully attached to target")
        print(f"\n\tTarget:\t{auto_target_name}")
        print(f"\tVolume:\t{pool_name}/{volume_name}\n")


def attach_volume_to_iscsi_target(ignore_error=None):
    global node
    for node in nodes:
        endpoint = f"/pools/{pool_name}/san/iscsi/targets/{target_name}/luns"
        data = dict(name=volume_name, mode='wt', device_handler='vdisk_blockio')
        ## P O S T
        post(endpoint,data)
        if error:
            if ignore_error is None:
                sys_exit_with_timestamp(f"Error: Cannot attach target: {target_name} to {volume_name} on node: {node}")

        print_with_timestamp(f"Volume: {pool_name}/{volume_name} has been successfully attached to target")
        print(f"\n\tTarget:\t{target_name}")
        print(f"\tVolume:\t{pool_name}/{volume_name}\n")


def detach_volume_from_iscsi_target(ignore_error=None):
    global node
    for node in nodes:
        # DELETE /pools/<string:poolname>/san/iscsi/targets/<string:target_name>/luns/<string:zvol>
        endpoint = f"/pools/{pool_name}/san/iscsi/targets/{target_name}/luns/{volume_name}"
        ## DELETE
        delete(endpoint)
        if error:
            if ignore_error is None:
                print_with_timestamp(f"{error}")
                sys_exit_with_timestamp(f"Error: Cannot detach volume: {volume_name} from {target_name} on node: {node}")

        print_with_timestamp(f"Volume: {pool_name}/{volume_name} has been successfully detached from target {target_name}")


def detach_disk_from_pool(ignore_error=None):
    global node
    global action_message
    action_message = f"Sending disk detach from pool request to: {node}"

    for node in nodes:
        # POST /pools/POOL_NAME/disks/DISK_ID/detach
        endpoint = f"/pools/{pool_name}/disks/{disk_wwn}/detach"
        ## P O S T
        post(endpoint,None)
        if error:
            if ignore_error is None:
                print_with_timestamp(f"{error}")
                sys_exit_with_timestamp(f"Error: Cannot detach disk: {disk_wwn} from {pool_name} on node: {node}")

        print_with_timestamp(f"Disk: {disk_wwn} has been successfully detached from pool {pool_name}")


def remove_disk_from_pool(ignore_error=None):
    global node
    global action_message
    action_message = f"Sending remove (delete) disk from pool request to: {node}"

    for node in nodes:
        # DELETE/pools/<string:poolname>/disks/<string:disk_id>
        endpoint = f"/pools/{pool_name}/disks/{disk_wwn}"
        ## DELETE
        delete(endpoint,None)
        if error:
            if ignore_error is None:
                print_with_timestamp(f"{error}")
                sys_exit_with_timestamp(f"Error: Cannot remove disk: {disk_wwn} from {pool_name} on node: {node}")

        print_with_timestamp(f"Disk: {disk_wwn} has been successfully removed from pool {pool_name}")


def attach_clone_to_target(ignore_error=None):
    global node
    for node in nodes:
        endpoint = f"/pools/{pool_name}/san/iscsi/targets/{auto_target_name}/luns"
        data = dict(name=clone_name)
        ## P O S T
        post(endpoint,data)
        if error:
            if ignore_error is None:
                sys_exit_with_timestamp(f"Error: Cannot attach target: {auto_target_name} to {clone_name} on node: {node}")

        print_with_timestamp(f"Clone: {clone_name} has been successfully attached to target")
        print(f"\n\tTarget:\t{auto_target_name}")
        print(f"\tClone:\t{clone_name}\n")


def create_share_for_auto_clone(ignore_error=None):
    global node
    for node in nodes:
        endpoint = '/shares'
        data = dict(name = share_name,
                    path = f"{pool_name}/{clone_name}",
                    smb = dict(enabled=True, visible=visible))   ### add visible=False
        ## P O S T
        post(endpoint,data)
        if error:
            sys_exit_with_timestamp(f"Error: Share: {share_name} creation on node: {node} failed")

        print_with_timestamp(f"Share for {pool_name}/{clone_name} has been successfully created")
        print(f"\n\tShare:\t\\\\{node}\{share_name}")
        print(f"\tClone:\t{pool_name}/{clone_name}\n")


def create_share():
    global node
    for node in nodes:

        shares = get('/shares')
        if shares and shares['entries'] and share_name in [share['name'] for share in shares['entries']]:
            print_with_timestamp(f"Info: Share: {share_name} already exist on node: {node}")
        else:

            endpoint = '/shares'
            data = dict(name=share_name,
                    path= f"{pool_name}/{volume_name}",
                    smb=dict(enabled=bool('SMB' in storage_type)),
                    nfs=dict(enabled=bool('NFS' in storage_type)))

            data = dict(name=share_name,
                    path= f"{pool_name}/{volume_name}",
                    smb=dict(enabled=bool('SMB' in storage_type), 
                            visible=True),  # Added visible=True
                    nfs=dict(enabled=bool('NFS' in storage_type)))
            ## P O S T
            post(endpoint,data)
            if error:
                sys_exit_with_timestamp(f"Error: Share: {share_name} creation on node: {node} failed")

            print_with_timestamp(f"Share for {pool_name}/{volume_name} has been successfully created")
            print(f"\n\tShare:\t\\\\{node}\{share_name}")
            print(f"\tDataset:\t{pool_name}/{volume_name}\n")


def create_new_backup_clone(vol_type):
    create_snapshot(vol_type)
    create_clone(vol_type)
    if vol_type == 'dataset':
        create_share_for_auto_clone()
    if vol_type == 'volume':
        create_target(ignore_error=True)
        attach_clone_to_target()


def create_existing_backup_clone(vol_type):
    create_clone_of_existing_snapshot(vol_type)
    if vol_type == 'dataset':
        create_share_for_auto_clone()
    if vol_type == 'volume':
        create_target(ignore_error=True)
        attach_clone_to_target()


def count_available_disks(jbods):
    if not jbods:
        sys_exit_with_timestamp('Error: No disks available')
    return [ bool(d) for jbod in jbods for d in jbod ].count(True)


def merge_sublists(list_of_lists):
    """
    merge list of sub_lists into single list
    """
    # return [ item for sub_list in list_of_lists for item in sub_list]
    return sum(list_of_lists,[])


def convert_jbods_to_id_only(jbods):
    return [ [(disk[2]) for disk in jbod] for jbod in jbods ]   ## (disk.size,disk.name,disk.id)


def split_for_metro_cluster(jbods,vdev_disks=2):
    """
    in case of METRO Cluster assume single JBOD in JBODs and split into 2 JBOD,
    first with disk.origin="local" and second with disk.origin="remote"
    and split into 4 JBODs for 4-way mirror (2 local and 2 remote) if vdev_disks=4
    """
    ## disk[3] => disk.origin
    ## split into 2 JBODs for 2-way mirror (1 local and 1 remote)
    jbods_2way_mirrors = [ [ disk for disk in jbod if disk[3] == place ] for jbod in jbods if jbod for place in ("local","remote") ]
    if vdev_disks == 2:
        return jbods_2way_mirrors
    ## split into 4 JBODs for 4-way mirror (2 local and 2 remote)
    jbods_4way_mirrors =[]
    for i in range(4):
        jbods_4way_mirrors.append(jbods_2way_mirrors[i%2][int(i/2)::2])
    return jbods_4way_mirrors


def remove_disks(jbods):
    available_disks = count_available_disks(jbods)
    if available_disks:
        jbods_disks_size = [ [disk[0] for disk in jbod]  for jbod in jbods ]
        all_disks_size = merge_sublists( jbods_disks_size ) ## convert lists of JBODs to single disks list
        average_disk_size = float(sum(all_disks_size)) / len(all_disks_size)
        if disk_size_range:
            ## do not remove if drives are in provided range
            return [[disk for disk in jbod if min(disk_size_range) <= disk[0] <= max(disk_size_range)] for jbod in jbods]

        ## do not remove if all drives are same size
        return [[disk for disk in jbod if disk[0] >= (average_disk_size - disk_size_tolerance)] for jbod in jbods]
    return jbods

def check_all_disks_size_equal_or_in_provided_range(jbods):
    jbods_disks_size  = [ [disk[0] for disk in jbod]  for jbod in jbods ]
    ## convert lists of JBODs to single disks list
    all_disks_size = merge_sublists( jbods_disks_size )
    if disk_size_range:
        in_range = max(all_disks_size) <= max(disk_size_range) and min(all_disks_size) >= min(disk_size_range)
        return bool(in_range)

    within_tolerance = (max(all_disks_size) - min(all_disks_size)) <= disk_size_tolerance

    if within_tolerance:
        return True

    max_disks_size, min_disks_size = map(bytes2human,(max(all_disks_size),min(all_disks_size)))
    print_with_timestamp(f"Error:\tAvaialable disks size (Max: {max_disks_size} Min: {min_disks_size}) \
                           \n\t\t\t\tare not within provided size tolerance: {disk_size_tolerance}")
    return False


def user_choice():

    while 1:
        try :
            choice = input('\tEnter your choice: ').upper()
            if choice in '':
                return "L"  ## treat pressed enter as "L"
            if choice in '0123456789LCQ':
                return choice
            print('\tInvalid choice')
        except KeyboardInterrupt:
            sys_exit( f"Interrupted{' '*13}")


def read_jbods_and_create_pool(choice='0'):

    global vdev_type,action_message

    action_message = f"Sending Create Pool request to: {node}"

    jbods = [[] for i in range(jbods_num)]
    given_jbods_num = jbods_num
    empty_jbod = True
    msg = None

    def run_menu(msg):
        print(f"""
        {line_separator}
         CREATE POOL MENU
        {line_separator}
         {",".join(map(str,range(given_jbods_num)))}\t: Read single Powered-ON JBOD disks (first JBOD = 0)
         L\t: List JBODs disks
         C\t: Create pool & quit
         Q\t: Quit
        {line_separator}""" )
        print(f"\tGiven JBODs number: {given_jbods_num}")
        print(f"\tPool to be created:\t{pool_name}: {vdevs_num}*{vdev_type}[{vdev_disks_num} disk]")
        if msg:
            print(f"\n\t{msg}\n\t")
        return user_choice() 

    while 1:

        if menu:
            choice = run_menu(msg)
        if choice in "01234567":
            jbod_number = int(choice)
            ## read disks        
            if jbod_number in range(jbods_num):
                ## read JBOD
                jbods[jbod_number] = read_jbod(jbod_number)
                jbods = remove_disks(jbods)   ##### REMOVE smaller disks 
                if metro:
                    ## metro mirror both nodes with 2-way (--vdev_disks_num=2)or 4-way mirror (--vdev_disks_num=4)
                    vdev_type = "mirror"
                    jbods = split_for_metro_cluster(jbods,vdev_disks_num)
                ## reset JBODs[i] if double serial number detected
                for i in range(jbods_num):
                    if i == jbod_number or not jbods[i]:
                        continue
                    for disk1 in jbods[i]:
                        for disk2 in jbods[jbod_number]:
                            if disk2 == disk1:
                                jbods[i] = []
                jbods_listing(jbods)
            ##
            available_disks = count_available_disks(jbods)
            msg = f"\n\tTotal: {available_disks} available disks found\n\tTotal: {vdev_disks_num*vdevs_num} disks required to create the pool"
            empty_jbod = False
            for i in range(jbods_num):
                if not jbods[i]:
                    empty_jbod = True
            ## non-interactive mode, run create after read
            if not menu:
                choice = "C"

        elif choice in "L":
            ## show
            msg = jbods_listing(jbods)

            ''' THIS IS FOR MULTI-JBOD TESTS ONLY
            empty_jbod=False
            jbods = [[(17179869184L, u'sdk', u'wwn-0x6000c2900d9d4b8ad978e58cbeb69ec0', u'local'),
                          (32212254720L, u'sdc', u'wwn-0x6000c2986862e791e2f6a3b3caf812ea', u'local'),
                          (17179869184L, u'sdam', u'wwn-0x6000c29dc9c757892bc52737dfbb514f', u'local'),
                          (17179869184L, u'sdo', u'wwn-0x6000c29bfa933b7440799713fada1fff', u'local'),
                          (17179869184L, u'sdac', u'wwn-0x6000c29f7112633f908c03f6ef8eefe4', u'local'),
                          (17179869184L, u'sdbe', u'wwn-0x6000c29854805e7bbac41c4ce3ffb8e8', u'local'),
                          (21474836480L, u'sdd', u'wwn-0x6000c29de582985eefa78d632794cc4b', u'local'),
                          (17179869184L, u'sdaw', u'wwn-0x6000c299210e5602e8403dea289a5928', u'local'),
                          (17179869184L, u'sdau', u'wwn-0x6000c29f717e083f8d6be2eb39f8e74f', u'local'),
                          (17179869184L, u'sdh', u'wwn-0x6000c290dba4fba83d8d884c9fb9842c', u'local'),
                          (21474836480L, u'sde', u'wwn-0x6000c293f13d726d45d4f4326f64355f', u'local'),
                          (17179869184L, u'sdx', u'wwn-0x6000c29468b1e4cd493a19bdcfcce6f2', u'local'),
                          (17179869184L, u'sdl', u'wwn-0x6000c296268358c7c8147a0903b5a5fb', u'local'),
                          (17179869184L, u'sdbg', u'wwn-0x6000c29a0bee64560f0feee77e63521e', u'local'),
                          (17179869184L, u'sdbb', u'wwn-0x6000c29781d7c00dbac4ee4eed25d912', u'local'),
                          (17179869184L, u'sdaq', u'wwn-0x6000c29b587e6f90be9b0f1b8c67005e', u'local'),
                          (17179869184L, u'sdy', u'wwn-0x6000c296df02bc1596cbd18ab662d849', u'local'),
                          (17179869184L, u'sdax', u'wwn-0x6000c29ec4950ff52bf3e64272d6fd9c', u'local'),
                          (17179869184L, u'sdao', u'wwn-0x6000c2971e1450958e706560f48dec0a', u'local'),
                          (17179869184L, u'sdak', u'wwn-0x6000c29cb591895a94331622c1c64939', u'local'),
                          (17179869184L, u'sds', u'wwn-0x6000c29d6eb8c1e890be8e1b686ac372', u'local'),
                          (17179869184L, u'sdaf', u'wwn-0x6000c296596cb4ee2e734309b54bcff8', u'local'),
                          (17179869184L, u'sdbf', u'wwn-0x6000c299f603587a5d830d4c7b4dd68b', u'local'),
                          (17179869184L, u'sdav', u'wwn-0x6000c29b3580f052ecc3e30873514d72', u'local'),
                          (17179869184L, u'sdal', u'wwn-0x6000c29b78b864c3b5b7c70b2fe9eeef', u'local'),
                          (17179869184L, u'sdbh', u'wwn-0x6000c2909e9e2aaad13f7704cc002d47', u'local'),
                          (17179869184L, u'sdah', u'wwn-0x6000c2989a0a32dad5d40ba5776f8df4', u'local'),
                          (17179869184L, u'sdat', u'wwn-0x6000c2995e16830ce57a0d9413daf7d0', u'local'),
                          (17179869184L, u'sdv', u'wwn-0x6000c29f4d2c68c01e3b6a455a162201', u'local')   ],
                         [(17179869184L, u'sdbd', u'wwn-0x6000c29f00824e15649b0351963dc27c', u'local'),
                          (17179869184L, u'sdu', u'wwn-0x6000c29007b2ae35b63cc05047013ef6', u'local'),
                          (17179869184L, u'sdar', u'wwn-0x6000c29ddc7b37aed467d5a3cf33daf4', u'local'),
                          (17179869184L, u'sdap', u'wwn-0x6000c292ce0a319183e7fb9c40fc19c3', u'local'),
                          (17179869184L, u'sdbc', u'wwn-0x6000c2915460fc60ccd67d16fd0d8ef4', u'local'),
                          (17179869184L, u'sdaz', u'wwn-0x6000c29b56b450debdeb7d1209059062', u'local'),
                          (17179869184L, u'sdm', u'wwn-0x6000c299e4c638aa23752db9445d4a36', u'local'),
                          (21474836480L, u'sdb', u'wwn-0x6000c29a7c6d0b97a1c4cf1b203de7ed', u'local'),
                          (17179869184L, u'sdae', u'wwn-0x6000c2993ef8671f5807b30bdf4a5413', u'local'),
                          (17179869184L, u'sdag', u'wwn-0x6000c29e083d0608e7019404fde4e9cd', u'local'),
                          (17179869184L, u'sdaj', u'wwn-0x6000c2926bee6c46e4fca43e00e5205b', u'local'),
                          (17179869184L, u'sdp', u'wwn-0x6000c29db7121eaa7d4ae894003d2bbc', u'local'),
                          (17179869184L, u'sdaa', u'wwn-0x6000c29d79893c1ef84a9908b56c2d03', u'local'),
                          (17179869184L, u'sdf', u'wwn-0x6000c29328576616cffc6ab83548f72a', u'local'),
                          (17179869184L, u'sdi', u'wwn-0x6000c29f188cd60fb61e94ccbf5b9866', u'local'),
                          (17179869184L, u'sdan', u'wwn-0x6000c2953556855f7b7fd44c1c9cf24a', u'local'),
                          (17179869184L, u'sdq', u'wwn-0x6000c29d09265ac946b7f356d416bdb9', u'local'),
                          (17179869184L, u'sdw', u'wwn-0x6000c290e44574da1c5dea8c26d37ad3', u'local'),
                          (17179869184L, u'sdab', u'wwn-0x6000c29181403197752d3e5770108536', u'local'),
                          (17179869184L, u'sdr', u'wwn-0x6000c292626888dd90670565df3b4140', u'local'),
                          (17179869184L, u'sdz', u'wwn-0x6000c29c2620ed48313cf2160f38d830', u'local'),
                          (17179869184L, u'sdai', u'wwn-0x6000c293a72aa3e73c22fa57294180ab', u'local'),
                          (17179869184L, u'sdad', u'wwn-0x6000c2998e7b43c2f6d88c15f595c71a', u'local'),
                          (17179869184L, u'sdj', u'wwn-0x6000c2903eab1bd60c4e88ccde16e2f2', u'local'),
                          (17179869184L, u'sdt', u'wwn-0x6000c29bc36b9cc348dc762c32396315', u'local'),
                          (17179869184L, u'sdba', u'wwn-0x6000c299e9d4fcb43bdb5eecb7cb0a55', u'local'),
                          (17179869184L, u'sday', u'wwn-0x6000c291c86b55a3a398cca93e624f69', u'local'),
                          (17179869184L, u'sdn', u'wwn-0x6000c29ad0d25a4badcc0d0fd90cb36f', u'local'),
                          (17179869184L, u'sdas', u'wwn-0x6000c29b4ca5b5bc4af7e354e1e50f28', u'local'),
                          (17179869184L, u'sdg', u'wwn-0x6000c2955f680ea82af988fd222ce8d9', u'local')]]'''
        elif choice in "C":
            if not menu:
                jbods = remove_disks(jbods)
                #msg = jbods_listing(jbods)
            ## create pool
            if empty_jbod:
                msg = 'At least one JBOD is empty. Please press 0,1,... in order to read JBODs disks.'
            else:
                if check_all_disks_size_equal_or_in_provided_range(jbods) is False:
                    msg = 'Disks with different size present. Please press "r" in order to remove smaller disks.'
                else:

                    jbods_id_only = convert_jbods_to_id_only(jbods)
                    required_disks_num = vdevs_num * vdev_disks_num
                    available_disks = count_available_disks(jbods_id_only)
                    if available_disks < required_disks_num:
                        msg =f"Error: {pool_name}: {vdevs_num}*{vdev_type}[{vdev_disks_num} disk]\
                             requires {required_disks_num} disks. {available_disks} disks available.\n"
                    else:
                        if jbods_num == 1 and not metro:
                            ## transpose single JBOD for JBODs [number_of_disks_in_vdev * number_of_vdevs]
                            jbods_id_only = list(zip(*[iter(jbods_id_only[0])] * vdevs_num ))
                            jbods_id_only = jbods_id_only[: vdev_disks_num]
                            create_pool(pool_name,vdev_type, jbods_id_only)
                        else:
                            ## limit to given vdevs_num & number_of_disks_in_jbod
                            ## number_of_disks_in_jbod = 1   : if single disk per jbod
                            ## number_of_disks_in_jbod = 2   : this is for raidz2 with 2 disk per jbod
                            ## number_of_disks_in_jbod = 3   : this is for raidz3 with 3 disk per jbod
                            jbods_id_only = [jbod[:vdevs_num * number_of_disks_in_jbod] for jbod in jbods_id_only]
                            create_pool(pool_name,vdev_type,jbods_id_only)
                        ##### reset
                        jbods = [[] for i in range(jbods_num)]
            ##
            break
        ## exit
        elif choice in "Q":
            break
        ## end-of-while loop
    ## display pool details
    if pool_name in get_pools_names():
        #print("\n\tNode {} {}: {}*{}[{} disk]".format(node, pool_name, *get_pool_details(node, pool_name)))
        vdevs_count, vdev_type, disks_per_vdev = get_pool_details(node, pool_name)
        print(f"\n\tNode {node} {pool_name}: {vdevs_count}*{vdev_type}[{disks_per_vdev} disk]")
        


def read_destination_flag(collection, resource_name):
    result = get(f'/odp/{collection}', api_version='v4')
    if error or not isinstance(result, dict) or not isinstance(result.get('entries'), list):
        sys_exit_with_timestamp(f'Error: Could not read ODP {collection}: {error or "unexpected response"}')

    flags = [entry.get('odp_destination_flag') for entry in result['entries']
             if entry.get('name') == resource_name]
    if len(flags) != 1 or not isinstance(flags[0], bool):
        sys_exit_with_timestamp(f'Error: ODP destination flag is unknown for {resource_name}')
    return flags[0]


def destination_flag_command():
    pool = quote(pool_name, safe='')
    resource_name = f'{pool_name}/{volume_name}'
    matching_collections = []
    for collection in ('volumes', 'nas-volumes'):
        resources = get(f'/pools/{pool}/{collection}')
        if error or not isinstance(resources, list):
            sys_exit_with_timestamp(f'Error: Could not list {collection} in {pool_name}: {error or "unexpected response"}')
        if any(resource.get('name') in (volume_name, resource_name) for resource in resources):
            matching_collections.append(collection)

    if len(matching_collections) != 1:
        sys_exit_with_timestamp(f'Error: Could not uniquely identify {resource_name} as a zvol or NAS dataset')

    collection, = matching_collections
    enabled = read_destination_flag(collection, resource_name)
    requested_enabled = destination_flag == 'enable'
    if action == 'set_destination_flag' and enabled != requested_enabled:
        resource = quote(volume_name, safe='')
        operation = 'set-destination-flag' if requested_enabled else 'detach'
        post(f'/odp/{collection}/{pool}/{resource}/{operation}', api_version='v4')
        if error:
            sys_exit_with_timestamp(f'Error: Could not {destination_flag} ODP destination flag for {resource_name}: {error}')
        enabled = read_destination_flag(collection, resource_name)
        if enabled != requested_enabled:
            state = 'enabled' if enabled else 'disabled'
            sys_exit_with_timestamp(f'Error: ODP destination flag remains {state} for {resource_name}')

    if json_output:
        return {'resource': resource_name, 'enabled': enabled}
    print('enabled' if enabled else 'disabled')


def read_odp_tasks():
    result = get('/odp/tasks', api_version='v4')
    if error or not isinstance(result, dict) or not isinstance(result.get('entries'), list):
        sys_exit_with_timestamp(f'Error: Could not list ODP tasks: {error or "unexpected response"}')

    tasks = result['entries']
    if any(not isinstance(task, dict) or not isinstance(task.get('name'), str) for task in tasks):
        sys_exit_with_timestamp('Error: Unexpected ODP task entry')
    return tasks


def list_odp_tasks():
    tasks = read_odp_tasks()
    if json_output:
        return tasks
    if not tasks:
        print('No ODP tasks configured.')
        return

    for task in tasks:
        print(f"{task['name']} (enabled: {task.get('enabled', 'unknown')})")
        print(f"  Source retention: {task.get('plan') or '-'}")
        for destination in task.get('destinations') or []:
            print(f"  Destination: {destination['dataset']} (retention: {destination.get('plan') or '-'})")


def read_odp_task(task_name):
    task_path = quote(task_name, safe='/')
    result = get(f'/odp/tasks/{task_path}', api_version='v4')
    if error or not isinstance(result, dict) or result.get('name') != task_name:
        sys_exit_with_timestamp(f'Error: Could not read ODP task {task_name}: {error or "unexpected response"}')

    return result


def get_odp_task():
    task = read_odp_task(task_name)
    if json_output:
        return task
    print(json.dumps(task, indent=2, ensure_ascii=False))


def create_odp_task():
    if any(task['name'] == odp_source for task in read_odp_tasks()):
        sys_exit_with_timestamp(f'Error: ODP task already exists for {odp_source}')

    post('/odp/tasks', {
        'name': odp_source,
        'plan': odp_retention,
        'destinations': [{'dataset': odp_destination, 'plan': odp_retention_dst}],
    }, api_version='v4')
    if error:
        sys_exit_with_timestamp(f'Error: Could not create ODP task for {odp_source}: {error}')

    print(json.dumps(read_odp_task(odp_source), indent=2, ensure_ascii=False))


def modify_odp_task():
    data = {}
    if odp_retention is not None:
        data['plan'] = odp_retention
    if odp_retention_dst is not None:
        destinations = read_odp_task(task_name).get('destinations')
        if not isinstance(destinations, list) or any(
            not isinstance(item, dict) or not isinstance(item.get('dataset'), str) for item in destinations
        ):
            sys_exit_with_timestamp(f'Error: Unexpected ODP destinations for {task_name}')
        if odp_destination is None and len(destinations) > 1:
            sys_exit_with_timestamp(f'Error: Specify --destination for {task_name}; it has multiple destinations')
        matches = [item for item in destinations if odp_destination is None or item['dataset'] == odp_destination]
        if len(matches) != 1:
            sys_exit_with_timestamp(f'Error: Could not identify one existing ODP destination for {task_name}')
        selected, = matches
        data['destinations'] = [
            dict(item, plan=odp_retention_dst) if item is selected else item
            for item in destinations
        ]

    put(f'/odp/tasks/{quote(task_name, safe="/")}', data, api_version='v4')
    if error:
        sys_exit_with_timestamp(f'Error: Could not modify ODP task {task_name}: {error}')

    print(json.dumps(read_odp_task(task_name), indent=2, ensure_ascii=False))


def delete_odp_task():
    delete('/odp/tasks', {'name': task_name}, api_version='v4')
    if error != '':
        sys_exit_with_timestamp(f'Error: Could not delete ODP task {task_name}: {error or "no response"}')
    if any(task['name'] == task_name for task in read_odp_tasks()):
        sys_exit_with_timestamp(f'Error: ODP task {task_name} is still listed after deletion')
    print_with_timestamp(f'Deleted ODP task {task_name}')


def set_odp_task_state():
    if all_odp_tasks:
        subject = 'all ODP tasks'
        post(f'/odp/{odp_task_state}-all-tasks', api_version='v4')
    else:
        subject = f'ODP task {task_name}'
        post(f'/odp/{odp_task_state}-task', {'name': task_name}, api_version='v4')
    if error:
        sys_exit_with_timestamp(f'Error: Could not {odp_task_state} {subject}: {error}')

    tasks = read_odp_tasks() if all_odp_tasks else [read_odp_task(task_name)]
    expected = 'on' if odp_task_state == 'enable' else 'off'
    unexpected = [task['name'] for task in tasks if task.get('enabled') != expected]
    if unexpected:
        sys_exit_with_timestamp(f'Error: Could not verify the requested state for: {", ".join(unexpected)}')

    state = 'enabled' if expected == 'on' else 'disabled'
    if all_odp_tasks:
        print(f'ODP tasks {state}: {len(tasks)}')
    else:
        print(f'{task_name}: {state}')


def restart_odp_tasks():
    post('/odp/restart-tasks', api_version='v4')
    if error:
        sys_exit_with_timestamp(f'Error: Could not restart ODP tasks: {error}')
    print('ODP restart request accepted.')


def print_table(rows):
    widths = [max(map(len, column)) for column in zip(*rows)]
    for row in rows:
        print('  '.join(value.ljust(width) for value, width in zip(row, widths)).rstrip())


def list_cluster_node_pools():
    endpoint = f'/cluster/nodes/{quote(cluster_node_id, safe="")}/pools'
    return report_pools(read_report_data(endpoint, list))


def list_pools():
    return report_pools(read_report_data('/pools', list))


def get_pool_initialize_status():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    vdevs = pool.get('vdevs')
    if pool.get('name') != pool_name or not isinstance(vdevs, list):
        sys_exit_with_timestamp(f'Error: Unexpected initialization data for pool {pool_name} on {node}')

    disks = []
    for vdev in vdevs:
        for disk in vdev.get('disks') or []:
            initialization = disk.get('initialize_data')
            if initialization is None:
                initialization = {}
            if not isinstance(initialization, dict):
                sys_exit_with_timestamp(f'Error: Unexpected initialization data for disk {disk["id"]} on {node}')
            disks.append({'vdev': vdev['name'], 'name': disk.get('name'), 'id': disk['id'],
                          'status': initialization.get('status'), 'progress': initialization.get('progress'),
                          'initialize_time': initialization.get('initialize_time')})
    if json_output:
        return {'pool': pool_name, 'disks': disks}
    if not disks:
        print(f'No disks reported for pool {pool_name}.')
        return

    fields = ('vdev', 'name', 'id', 'status', 'progress', 'initialize_time')
    rows = [('VDEV', 'DEVICE', 'DISK ID', 'INITIALIZATION STATUS', 'PROGRESS (%)', 'INITIALIZE TIME (UNIX)')]
    rows.extend(tuple('-' if disk[field] in (None, '') else str(disk[field]) for field in fields)
                for disk in disks)
    print_table(rows)


def get_pool_trim_status():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    autotrim = pool.get('autotrim')
    vdevs = pool.get('vdevs')
    if pool.get('name') != pool_name or not isinstance(vdevs, list) or type(autotrim) not in (bool, type(None)):
        sys_exit_with_timestamp(f'Error: Unexpected TRIM data for pool {pool_name} on {node}')

    disks = []
    for vdev in vdevs:
        for disk in vdev.get('disks') or []:
            trim = disk.get('trim_data') or {}
            disks.append({'vdev': vdev['name'], 'name': disk.get('name'), 'id': disk['id'],
                          'status': trim.get('status'), 'progress': trim.get('progress'),
                          'trim_time': trim.get('trim_time')})
    if json_output:
        return {'pool': pool_name, 'autotrim': autotrim, 'disks': disks}

    labels = {True: 'enabled', False: 'disabled', None: '-'}
    print_table([('POOL', 'AUTOTRIM'), (pool_name, labels[autotrim])])
    if not disks:
        return
    print()
    fields = ('vdev', 'name', 'id', 'status', 'progress', 'trim_time')
    rows = [('VDEV', 'DEVICE', 'DISK ID', 'TRIM STATUS', 'PROGRESS', 'TRIM TIME')]
    rows.extend(tuple('-' if disk[field] in (None, '') else str(disk[field]) for field in fields)
                for disk in disks)
    print_table(rows)


def get_pool_scrub_schedule():
    endpoint = f'/pools/{quote(pool_name, safe="")}/scrub/scheduler'
    schedule = read_report_data(endpoint, list)
    if not all(isinstance(entry, dict) for entry in schedule):
        sys_exit_with_timestamp(f'Error: Unexpected scrub schedule for pool {pool_name} on {node}')
    if json_output:
        return schedule
    if not schedule:
        print(f'No scrub schedule configured for pool {pool_name}.')
        return

    fields = ('minute', 'hour', 'day_of_the_month', 'month_of_the_year', 'day_of_the_week', 'last_time_started')
    rows = [('MINUTE', 'HOUR', 'DAY OF MONTH', 'MONTH', 'DAY OF WEEK', 'LAST STARTED')]
    for entry in schedule:
        values = (entry.get(field) for field in fields)
        rows.append(tuple('-' if value in (None, '') else str(value) for value in values))
    print_table(rows)


def get_pool_available_percent():
    return report_pool_capacity('available_percent', 'Available capacity (%)')


def get_pool_usage_percent():
    return report_pool_capacity('usage_percent', 'Used capacity (%)')


def get_pool_used():
    return report_pool_capacity('used_bytes', 'Used capacity (bytes)')


def get_pool_available():
    return report_pool_capacity('available_bytes', 'Available capacity (bytes)')


def get_pool_size():
    return report_pool_capacity('size_bytes', 'Total capacity (bytes)')


def get_pool_readonly_status():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    if pool.get('name') != pool_name:
        sys_exit_with_timestamp(f'Error: Unexpected pool name for {pool_name} on {node}')

    readonly = pool.get('readonly')
    if isinstance(readonly, str):
        readonly = {'on': True, 'off': False}.get(readonly.strip().lower())
    if not isinstance(readonly, bool):
        readonly = None
    if json_output:
        return {'pool': pool_name, 'readonly': readonly}

    labels = {True: 'enabled', False: 'disabled', None: 'Unavailable'}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Read-only', labels[readonly])])


def get_pool_multihost_status():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    if pool.get('name') != pool_name:
        sys_exit_with_timestamp(f'Error: Unexpected pool name for {pool_name} on {node}')

    multihost = pool.get('multihost')
    if isinstance(multihost, str):
        multihost = {'on': True, 'off': False}.get(multihost.strip().lower())
    if not isinstance(multihost, bool):
        multihost = None
    if json_output:
        return {'pool': pool_name, 'multihost': multihost}

    labels = {True: 'enabled', False: 'disabled', None: 'Unavailable'}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Multihost', labels[multihost])])


def get_pool_failmode():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    if pool.get('name') != pool_name:
        sys_exit_with_timestamp(f'Error: Unexpected pool name for {pool_name} on {node}')

    value = pool.get('failmode')
    mode = value.strip().lower() if isinstance(value, str) else None
    if mode not in ('wait', 'continue', 'panic'):
        mode = None
    if json_output:
        return {'pool': pool_name, 'failmode': mode}

    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Failmode', mode or 'Unavailable')])


def get_pool_autoexpand_status():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    if pool.get('name') != pool_name:
        sys_exit_with_timestamp(f'Error: Unexpected pool name for {pool_name} on {node}')

    enabled = pool.get('autoexpand')
    if isinstance(enabled, str):
        enabled = {'on': True, 'off': False}.get(enabled.strip().lower())
    if not isinstance(enabled, bool):
        enabled = None
    if json_output:
        return {'pool': pool_name, 'enabled': enabled}

    labels = {True: 'enabled', False: 'disabled', None: 'Unavailable'}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Autoexpand', labels[enabled])])


def get_pool_expand_size():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    if pool.get('name') != pool_name:
        sys_exit_with_timestamp(f'Error: Unexpected pool name for {pool_name} on {node}')

    value = str(pool.get('expand_size', pool.get('expandsize'))).strip()
    size = int(value) if value.isascii() and value.isdecimal() and len(value) <= 20 else None
    if json_output:
        return {'pool': pool_name, 'expand_size_bytes': size}

    display = 'Unavailable' if size is None else str(size)
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Expandable capacity (bytes)', display)])


def get_pool_fragmentation():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    if pool.get('name') != pool_name:
        sys_exit_with_timestamp(f'Error: Unexpected pool name for {pool_name} on {node}')

    value = pool.get('fragmentation')
    if isinstance(value, str):
        value = value.strip().removesuffix('%')
        value = int(value) if value.isascii() and value.isdecimal() and len(value) <= 3 else None
    percent = value if type(value) is int and 0 <= value <= 100 else None
    if json_output:
        return {'pool': pool_name, 'fragmentation_percent': percent}

    display = 'Unavailable' if percent is None else str(percent)
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Fragmentation (%)', display)])


def get_pool_capacity():
    fields = (
        ('size_bytes', 'Total capacity (bytes)'),
        ('used_bytes', 'Used capacity (bytes)'),
        ('available_bytes', 'Available capacity (bytes)'),
        ('usage_percent', 'Used capacity (%)'),
        ('available_percent', 'Available capacity (%)'),
    )
    return print_pool_capacity_report(fields)


def report_pool_capacity(field, label):
    return print_pool_capacity_report(((field, label),))


def print_pool_capacity_report(fields):
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    if pool.get('name') != pool_name:
        sys_exit_with_timestamp(f'Error: Unexpected pool name for {pool_name} on {node}')
    summary = pool_summary(pool)
    total = summary['size_bytes']
    available = summary['available_bytes']
    used = total - available if total is not None and available is not None and total >= available else None
    summary['used_bytes'] = used
    summary['usage_percent'] = round(used * 100 / total, 2) if used is not None and total else None
    summary['available_percent'] = round(available * 100 / total, 2) if used is not None and total else None
    if json_output:
        return {'pool': pool_name, **{field: summary[field] for field, _ in fields}}
    rows = [('PROPERTY', 'VALUE'), ('Pool', pool_name)]
    for field, label in fields:
        value = summary[field]
        rows.append((label, '-' if value is None else str(value)))
    print_table(rows)


def get_pool_health():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    health = pool.get('health')
    if pool.get('name') != pool_name or not isinstance(health, str) or not health.strip():
        sys_exit_with_timestamp(f'Error: Unexpected health for pool {pool_name} on {node}')
    if json_output:
        return {'pool': pool_name, 'health': health}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Health', health)])


def get_pool_status():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    health = pool.get('health')
    status = pool.get('status')
    if pool.get('name') != pool_name or not isinstance(health, str) or type(status) is not int:
        sys_exit_with_timestamp(f'Error: Unexpected status for pool {pool_name} on {node}')
    if json_output:
        return {'pool': pool_name, 'health': health, 'status': status}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Health', health), ('Status code', str(status))])


def get_pool_operation():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    operation = pool.get('operation')
    if pool.get('name') != pool_name or not isinstance(operation, str) or not operation.strip():
        sys_exit_with_timestamp(f'Error: Unexpected operation for pool {pool_name} on {node}')
    if json_output:
        return {'pool': pool_name, 'operation': operation}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Operation', operation)])


def get_pool_license_storage_capacity():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    capacity = pool.get('license_storage_capacity')
    if pool.get('name') != pool_name or type(capacity) is not int:
        sys_exit_with_timestamp(f'Error: Unexpected licensed storage capacity for pool {pool_name} on {node}')
    if json_output:
        return {'pool': pool_name, 'license_storage_capacity': capacity}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name),
                 ('Licensed storage capacity (bytes)', str(capacity))])


def get_pool_sysvol_upgrade_status():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    status = pool.get('sysvol_upgrade')
    if pool.get('name') != pool_name or not isinstance(status, str) or not status.strip():
        sys_exit_with_timestamp(f'Error: Unexpected system volume upgrade status for pool {pool_name} on {node}')
    if json_output:
        return {'pool': pool_name, 'sysvol_upgrade': status}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('sysvol_upgrade', status)])


def get_pool_special_small_blocks():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    value = pool.get('special_small_blocks')
    if pool.get('name') != pool_name or type(value) not in (str, int):
        sys_exit_with_timestamp(f'Error: Unexpected special_small_blocks setting for pool {pool_name} on {node}')
    if json_output:
        return {'pool': pool_name, 'special_small_blocks': value}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('special_small_blocks', str(value))])


def get_pool_import_status():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    status = pool.get('import_status')
    if pool.get('name') != pool_name or (status is not None and not isinstance(status, dict)):
        sys_exit_with_timestamp(f'Error: Unexpected import status for pool {pool_name} on {node}')

    result = (status or {}).get('import_successful')
    steps = (status or {}).get('import_steps')
    if ((result is not None and not isinstance(result, bool)) or
            (steps is not None and not isinstance(steps, dict))):
        sys_exit_with_timestamp(f'Error: Unexpected import result for pool {pool_name} on {node}')
    if json_output:
        return {'pool': pool_name, 'import_status': status}

    labels = {True: 'successful', False: 'failed', None: '-'}
    rows = [('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Import', labels[result])]
    for step, value in (steps or {}).items():
        display = labels[value] if value is None or isinstance(value, bool) else str(value)
        rows.append((step, display))
    print_table(rows)


def get_pool_autoreplace_status():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    enabled = pool.get('autoreplace')
    if pool.get('name') != pool_name or not isinstance(enabled, bool):
        sys_exit_with_timestamp(f'Error: Unexpected autoreplace status for pool {pool_name} on {node}')
    if json_output:
        return {'pool': pool_name, 'enabled': enabled}

    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name),
                 ('Autoreplace', 'enabled' if enabled else 'disabled')])


def get_pool_dedup_status():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    dedup_enabled = pool.get('deduplication_enabled')
    ratio = pool.get('deduplication_rate')
    if (pool.get('name') != pool_name or (dedup_enabled is not None and type(dedup_enabled) is not bool)
            or (ratio is not None and type(ratio) not in (str, int, float))):
        sys_exit_with_timestamp(f'Error: Unexpected deduplication status for pool {pool_name} on {node}')
    if json_output:
        return {'pool': pool_name, 'enabled': dedup_enabled, 'ratio': ratio}

    state = {True: 'enabled', False: 'disabled', None: '-'}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Deduplication', state[dedup_enabled]),
                 ('Ratio', '-' if ratio in (None, '') else str(ratio))])


def get_pool_encryption_status():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    encryption = pool.get('encryption')
    password_configured = pool.get('is_pool_encryption_password_configured')
    if pool.get('name') != pool_name or (encryption is not None and not isinstance(encryption, dict)):
        sys_exit_with_timestamp(f'Error: Unexpected encryption data for pool {pool_name} on {node}')
    encryption_enabled = (encryption or {}).get('enabled')
    if any(value is not None and not isinstance(value, bool) for value in (encryption_enabled, password_configured)):
        sys_exit_with_timestamp(f'Error: Unexpected encryption status for pool {pool_name} on {node}')
    if json_output:
        return {'pool': pool_name, 'enabled': encryption_enabled, 'password_configured': password_configured}

    state = {True: 'enabled', False: 'disabled', None: '-'}
    configured = {True: 'yes', False: 'no', None: '-'}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('Encryption', state[encryption_enabled]),
                 ('Password configured', configured[password_configured])])


def get_pool_iostats():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    stats = pool.get('iostats')
    if pool.get('name') != pool_name or not isinstance(stats, dict):
        sys_exit_with_timestamp(f'Error: Unexpected I/O statistics for pool {pool_name} on {node}')
    if json_output:
        return {'pool': pool_name, 'iostats': stats}

    rows = [('PROPERTY', 'VALUE'), ('Pool', pool_name)]
    for key, value in stats.items():
        rows.append((key, '-' if value is None else str(value)))
    print_table(rows)


def get_pool_resilver_status():
    scan = read_pool_scan()
    if scan and scan.get('type') == 'resilver':
        return report_pool_scan(scan)
    if json_output:
        return {'pool': pool_name, 'scan': None}
    print_table([('PROPERTY', 'VALUE'), ('Pool', pool_name), ('State', 'No resilver reported')])


def get_pool_scrub_status():
    return report_pool_scan(read_pool_scan())


def read_pool_scan():
    pool = read_report_data(f'/pools/{quote(pool_name, safe="")}', dict)
    scan = pool.get('scan')
    if pool.get('name') != pool_name or (scan is not None and not isinstance(scan, dict)):
        sys_exit_with_timestamp(f'Error: Unexpected scan status for pool {pool_name} on {node}')
    return scan


def report_pool_scan(scan):
    if json_output:
        return {'pool': pool_name, 'scan': scan}

    rows = [('PROPERTY', 'VALUE'), ('Pool', pool_name)]
    for label, field in (('Scan type', 'type'), ('State', 'state'), ('Progress (%)', 'percent'),
                         ('Errors', 'errors'), ('Scanned', 'scanned'), ('Repaired', 'repaired'),
                         ('Minutes remaining', 'mins_left')):
        value = (scan or {}).get(field)
        rows.append((label, '-' if value in (None, '') else str(value)))
    print_table(rows)


def get_pool():
    endpoint = f'/pools/{quote(pool_name, safe="")}'
    return report_pool_details(read_report_data(endpoint, dict), node)


def get_cluster_node_pool():
    endpoint = f'/cluster/nodes/{quote(cluster_node_id, safe="")}/pools/{quote(pool_name, safe="")}'
    pool = read_report_data(endpoint, dict)
    return report_pool_details(pool, f'cluster node {cluster_node_id} on {node}', node_id=cluster_node_id)


def report_pool_details(pool, location, *, node_id=None):
    if pool.get('name') != pool_name:
        sys_exit_with_timestamp(f'Error: Unexpected pool name for {location}')
    result = {'pool_id': pool.get('id'), **pool_summary(pool)}
    header = ('POOL ID', 'POOL', 'HEALTH', 'SIZE (BYTES)', 'AVAILABLE (BYTES)')
    if node_id is not None:
        result = {'node_id': node_id, **result}
        header = ('NODE ID', *header)
    if json_output:
        return result

    row = tuple('-' if value is None else str(value) for value in result.values())
    print_table([header, row])


def pool_summary(pool):
    entry = {'name': pool['name'], 'health': pool.get('health')}
    for field in ('size', 'available'):
        value = str(pool.get(field))
        entry[f'{field}_bytes'] = int(value) if value.isascii() and value.isdecimal() else None
    return entry


def report_pools(pools):
    result = [pool_summary(pool) for pool in sorted(pools, key=lambda item: item['name'])]

    if json_output:
        return result
    if not result:
        print('No pools found.')
        return

    rows = [('POOL', 'HEALTH', 'SIZE (BYTES)', 'AVAILABLE (BYTES)')]
    for entry in result:
        rows.append(tuple('-' if value is None else str(value) for value in entry.values()))
    print_table(rows)


def list_shares():
    data = read_report_data('/shares?page=0&per_page=0&sort_by=name&order=asc', dict)
    entries = data.get('entries')
    if not isinstance(entries, list):
        sys_exit_with_timestamp(f'Error: Unexpected share list from {node}')

    result = []
    for share in entries:
        path = share['path']
        if path != pool_name and not path.startswith(f'{pool_name}/'):
            continue
        entry = {'name': share['name'], 'path': path}
        for protocol in ('smb', 'nfs'):
            settings = share.get(protocol)
            entry[f'{protocol}_enabled'] = settings.get('enabled') if isinstance(settings, dict) else None
        result.append(entry)

    if json_output:
        return result
    if not result:
        print(f'No NAS shares in {pool_name}.')
        return

    labels = {True: 'enabled', False: 'disabled', None: '-'}
    rows = [('SHARE', 'PATH', 'SMB', 'NFS')]
    for entry in result:
        rows.append((entry['name'], entry['path'], labels[entry['smb_enabled']], labels[entry['nfs_enabled']]))
    print_table(rows)


def list_volumes():
    pool_path = f'/pools/{quote(pool_name, safe="")}'
    result = []
    for collection, kind in (('volumes', 'zvol'), ('nas-volumes', 'dataset')):
        for volume in read_report_data(f'{pool_path}/{collection}', list):
            name = volume['name']
            entry = {'name': name, 'full_name': volume.get('full_name') or f'{pool_name}/{name}', 'type': kind}
            for label, field in (('size_bytes', 'volsize'), ('used_bytes', 'used'), ('available_bytes', 'available')):
                value = volume.get(field)
                entry[label] = int(value) if str(value).isascii() and str(value).isdecimal() else None
            result.append(entry)
    result.sort(key=lambda entry: entry['full_name'])
    if json_output:
        return result
    if not result:
        print(f'No zvols or NAS datasets in {pool_name}.')
        return

    rows = [('VOLUME', 'TYPE', 'SIZE', 'USED', 'AVAILABLE')]
    for entry in result:
        sizes = [
            '-' if value is None else f'{value} B' if value < 1024
            else bytes2human(value, format='%(value).2f %(symbol)sB', symbols='iec')
            for value in (entry['size_bytes'], entry['used_bytes'], entry['available_bytes'])
        ]
        rows.append((entry['full_name'], entry['type'], *sizes))
    print_table(rows)


def get_pool_vdev_disk():
    vdev_path = f'/pools/{quote(pool_name, safe="")}/vdevs/{quote(pool_vdev_name, safe="")}'
    endpoint = f'{vdev_path}/disks/{quote(disk_id, safe="")}'
    return report_disk_details(endpoint, f'vdev {pool_vdev_name} in pool {pool_name}')


def list_pool_vdev_disks():
    vdev_path = f'/pools/{quote(pool_name, safe="")}/vdevs/{quote(pool_vdev_name, safe="")}'
    data = read_report_data(f'{vdev_path}/disks', dict)
    disks = [data[key] for key in sorted(data)]
    if not all(isinstance(disk, dict) and isinstance(disk.get('id'), str) for disk in disks):
        sys_exit_with_timestamp(f'Error: Unexpected disk list for vdev {pool_vdev_name} in pool {pool_name} on {node}')
    return report_disks(disks, f'No disks reported for vdev {pool_vdev_name} in pool {pool_name}.')


def get_pool_vdev():
    endpoint = f'/pools/{quote(pool_name, safe="")}/vdevs/{quote(pool_vdev_name, safe="")}'
    vdev = read_report_data(endpoint, dict)
    if vdev.get('name') != pool_vdev_name:
        sys_exit_with_timestamp(f'Error: Unexpected vdev name for pool {pool_name} on {node}')
    if json_output:
        return vdev
    print_pool_vdevs([vdev])


def list_pool_vdevs():
    endpoint = f'/pools/{quote(pool_name, safe="")}/vdevs'
    data = read_report_data(endpoint, dict)
    vdevs = [data[name] for name in sorted(data)]
    if not all(isinstance(vdev, dict) and isinstance(vdev.get('name'), str) for vdev in vdevs):
        sys_exit_with_timestamp(f'Error: Unexpected vdev list for pool {pool_name} on {node}')
    if json_output:
        return vdevs
    if not vdevs:
        print(f'No vdevs reported for pool {pool_name}.')
        return

    print_pool_vdevs(vdevs)


def print_pool_vdevs(vdevs):
    rows = [('VDEV', 'TYPE', 'HEALTH', 'DISKS')]
    for vdev in vdevs:
        disks = vdev.get('disks')
        count = str(len(disks)) if isinstance(disks, list) else '-'
        rows.append((vdev['name'], vdev.get('type') or '-', vdev.get('health') or '-', count))
    print_table(rows)


def get_pool_disk():
    pool_path = f'/pools/{quote(pool_name, safe="")}'
    endpoint = f'{pool_path}/disks/{quote(disk_id, safe="")}'
    return report_disk_details(endpoint, f'pool {pool_name}')


def report_disk_details(endpoint, location):
    disk = read_report_data(endpoint, dict)
    if disk.get('id') != disk_id:
        sys_exit_with_timestamp(f'Error: Unexpected disk ID for {location} on {node}')
    if json_output:
        return disk
    print_disks([disk])


def list_pool_disks():
    endpoint = f'/pools/{quote(pool_name, safe="")}/disks'
    disks = read_report_data(endpoint, list)
    return report_disks(disks, f'No disks reported for pool {pool_name}.')


def list_disks():
    disks = get('/disks')
    if error or not isinstance(disks, list):
        sys_exit_with_timestamp(f'Error: Could not list disks: {error or "unexpected response"}')
    return report_disks(disks, 'No disks reported.')


def report_disks(disks, empty_message):
    if json_output:
        return disks
    if not disks:
        print(empty_message)
        return

    print_disks(disks)


def print_disks(disks):
    rows = [('DEVICE', 'MODEL', 'SERIAL NUMBER', 'SIZE', 'DISK ID')]
    for disk in disks:
        disk_size = disk.get('size')
        size_label = '-'
        if isinstance(disk_size, int) and disk_size >= 0:
            size_label = (
                bytes2human(disk_size, format='%(value).2f %(symbol)sB', symbols='iec')
                if disk_size >= 1024 else f'{disk_size} B'
            )
        rows.append((disk.get('name') or '-', disk.get('model') or '-', disk.get('sn') or '-',
                     size_label, disk['id']))

    print_table(rows)


def disk_health():
    endpoint = '/disks/smart'
    if disk_id is not None:
        result = get(f'{endpoint}/{quote(disk_id, safe="")}', api_version='v4')
        if error or not isinstance(result, dict) or not isinstance(result.get('device_name'), str):
            sys_exit_with_timestamp(f'Error: Could not read SMART data for {disk_id}: {error or "unexpected response"}')
        if json_output:
            return result
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    disks = get(endpoint, api_version='v4')
    if error or not isinstance(disks, list):
        sys_exit_with_timestamp(f'Error: Could not list disk SMART results: {error or "unexpected response"}')
    if json_output:
        return disks
    if not disks:
        print('No disks reported.')
        return

    for disk in disks:
        result = disk.get('smart_test_passed')
        status = 'passed' if result is True else 'failed' if result is False else 'unknown'
        load_error = ' (SMART read error reported)' if disk.get('smart_load_error') else ''
        print(f'{disk["name"]} [{disk["id"]}]: {status}{load_error}')


def read_iscsi_targets():
    result = []
    for pool in read_report_data('/pools', list):
        name = pool['name']
        endpoint = f'/pools/{quote(name, safe="")}/san/iscsi/targets'
        for target in read_report_data(endpoint, list):
            result.append({'pool': name, 'name': target['name']})
    return sorted(result, key=lambda target: (target['pool'], target['name']))


def list_iscsi_targets():
    result = read_iscsi_targets()

    if json_output:
        return result
    if not result:
        print(f'No iSCSI targets on {node}.')
        return

    rows = [('POOL', 'TARGET')]
    rows.extend((target['pool'], target['name']) for target in result)
    print_table(rows)


def list_iscsi_luns():
    result = []
    for target in read_iscsi_targets():
        pool = quote(target['pool'], safe='')
        name = quote(target['name'], safe='')
        endpoint = f'/pools/{pool}/san/iscsi/targets/{name}/luns'
        for lun in sorted(read_report_data(endpoint, list), key=lambda item: int(item['lun'])):
            result.append({'pool': target['pool'], 'target': target['name'],
                           'lun': int(lun['lun']), 'name': lun['name']})

    if json_output:
        return result
    if not result:
        print(f'No iSCSI LUNs on {node}.')
        return

    rows = [('POOL', 'TARGET', 'LUN', 'ZVOL')]
    rows.extend((entry['pool'], entry['target'], str(entry['lun']), entry['name']) for entry in result)
    print_table(rows)


def get_cluster_node_fc_target():
    endpoint = f'/cluster/nodes/{quote(cluster_node_id, safe="")}/fc-targets/{quote(fc_target_wwn, safe="")}'
    target = read_report_data(endpoint, dict)
    wwn = target.get('wwn')
    if not isinstance(wwn, str) or wwn.lower() != fc_target_wwn:
        sys_exit_with_timestamp(f'Error: Unexpected Fibre Channel target WWN from {node}')
    if json_output:
        return target
    print_fc_targets([target])


def list_cluster_node_fc_targets():
    endpoint = f'/cluster/nodes/{quote(cluster_node_id, safe="")}/fc-targets'
    return report_fc_targets(read_report_data(endpoint, list), f'cluster node {cluster_node_id}')


def list_fc_targets():
    return report_fc_targets(read_report_data('/san/fc/targets', list), node)


def report_fc_targets(targets, location):
    targets = sorted(targets, key=lambda target: target['wwn'])
    if json_output:
        return targets
    if not targets:
        print(f'No Fibre Channel targets on {location}.')
        return

    print_fc_targets(targets)


def print_fc_targets(targets):
    rows = [('WWN', 'ALIAS', 'STATUS', 'TARGET MODE', 'HARDWARE', 'PARENT HOST')]
    flags = {True: 'yes', False: 'no', None: '-'}
    for target in targets:
        rows.append((target['wwn'], target.get('alias') or '-', target.get('status') or '-',
                     flags[target.get('is_target_mode_enabled')], flags[target.get('is_hw_target')],
                     target.get('parent_host') or '-'))
    print_table(rows)


def read_fc_groups():
    for pool in read_report_data('/pools', list):
        name = pool['name']
        endpoint = f'/pools/{quote(name, safe="")}/san/fc/groups'
        for group in read_report_data(endpoint, list):
            yield name, group


def list_fc_groups():
    result = [{'pool': pool, 'name': group['name'], 'alias': group.get('alias'),
               'active': group.get('active')} for pool, group in read_fc_groups()]
    result.sort(key=lambda entry: (entry['pool'], entry['name']))
    if json_output:
        return result
    if not result:
        print(f'No Fibre Channel groups on {node}.')
        return

    rows = [('POOL', 'FC GROUP', 'ALIAS', 'ACTIVE')]
    labels = {True: 'yes', False: 'no', None: '-'}
    rows.extend((entry['pool'], entry['name'], entry['alias'] or '-', labels[entry['active']])
                for entry in result)
    print_table(rows)


def list_fc_luns():
    result = []
    for pool, group in read_fc_groups():
        luns = group.get('luns')
        if not isinstance(luns, list):
            sys_exit_with_timestamp(f'Error: Unexpected LUN list for FC group {pool}/{group["name"]}')
        for lun in luns:
            result.append({'pool': pool, 'group': group['name'],
                           'lun': int(lun['lun']), 'volume_name': lun['volume_name']})
    result.sort(key=lambda entry: (entry['pool'], entry['group'], entry['lun']))

    if json_output:
        return result
    if not result:
        print(f'No Fibre Channel LUNs on {node}.')
        return

    rows = [('POOL', 'FC GROUP', 'LUN', 'VOLUME')]
    rows.extend((entry['pool'], entry['group'], str(entry['lun']), entry['volume_name']) for entry in result)
    print_table(rows)


def list_fc_initiators():
    result = []
    for pool in read_report_data('/pools', list):
        name = pool['name']
        endpoint = f'/pools/{quote(name, safe="")}/san/fc/initiators'
        for initiator in read_report_data(endpoint, list):
            result.append({'pool': name, 'wwn': initiator['wwn'], 'alias': initiator.get('alias')})
    result.sort(key=lambda entry: (entry['pool'], entry['wwn']))

    if json_output:
        return result
    if not result:
        print(f'No Fibre Channel initiators on {node}.')
        return

    rows = [('POOL', 'WWN', 'ALIAS')]
    rows.extend((entry['pool'], entry['wwn'], entry['alias'] or '-') for entry in result)
    print_table(rows)


def list_iscsi_initiators():
    sessions = read_report_data('/san/iscsi/targets/sessions/by-initiator', dict, api_version='v4')
    result = []
    for name, connections in sorted(sessions.items()):
        targets = sorted({connection['target_name'] for connection in connections})
        result.append({'name': name, 'targets': targets})

    if json_output:
        return result
    if not result:
        print(f'No active iSCSI initiators on {node}.')
        return

    rows = [('INITIATOR', 'TARGETS')]
    rows.extend((entry['name'], ', '.join(entry['targets']) or '-') for entry in result)
    print_table(rows)


def get_default_gateway():
    data = read_report_data('/network/default-gateway', dict)
    interface = data.get('interface') or None
    gateway = None
    if interface:
        endpoint = f'/network/interfaces/{quote(interface, safe="")}'
        gateway = read_report_data(endpoint, dict).get('gateway') or None

    if json_output:
        return {'interface': interface, 'gateway': gateway}
    if not interface:
        print(f'No default gateway interface configured on {node}.')
        return

    print_table([('INTERFACE', 'GATEWAY'), (interface, gateway or '-')])


def list_dns_servers():
    return list_configured_servers('/network/dns', 'DNS')


def list_cluster_disks(origin, location):
    disks = [disk for disk in read_report_data('/disks', list) if disk.get('origin') == origin]
    return report_cluster_disks(disks, location)


def list_cluster_shared_disks():
    global node
    members = read_report_data('/cluster/nodes', list)
    peers = [member.get('address') for member in members if member.get('localnode') is False]
    if not peers:
        return report_cluster_disks([], 'shared')

    local_disks = read_report_data('/disks', list)
    original_node = node
    peer_ids = set()
    try:
        for address in peers:
            if not isinstance(address, str) or not valid_ip(address):
                sys_exit_with_timestamp(f'Error: Invalid cluster peer address reported by {original_node}')
            node = address
            peer_ids.update(disk['id'] for disk in read_report_data('/disks', list)
                            if disk.get('origin') == 'local' and disk.get('missing') is False)
    finally:
        node = original_node

    shared = [disk for disk in local_disks if disk.get('origin') == 'local'
              and disk.get('missing') is False and disk['id'] in peer_ids]
    return report_cluster_disks(shared, 'shared')


def report_cluster_disks(disks, location):
    if json_output:
        return disks
    if not disks:
        print(f'No cluster {location} disks reported by {node}.')
        return

    rows = [('DEVICE', 'DISK ID', 'POOL', 'SIZE (BYTES)', 'MISSING')]
    for disk in disks:
        size = disk.get('size')
        missing = disk.get('missing')
        rows.append((disk.get('name') or '-', disk['id'], disk.get('pool_name') or '-',
                     '-' if size is None else str(size), {True: 'yes', False: 'no'}.get(missing, '-')))
    print_table(rows)


def get_cluster_remote_disk_path():
    path = read_report_data(f'/cluster/remote-disks/paths/{cluster_path_id}', dict)
    if type(path.get('id')) is not int or path['id'] != cluster_path_id:
        sys_exit_with_timestamp(f'Error: Unexpected remote disk path ID from {node}')
    if json_output:
        return path
    print_cluster_remote_disk_paths([path])


def list_cluster_remote_disk_paths():
    paths = read_report_data('/cluster/remote-disks/paths', list)
    if json_output:
        return paths
    if not paths:
        print(f'No cluster remote disk paths reported by {node}.')
        return
    print_cluster_remote_disk_paths(paths)


def print_cluster_remote_disk_paths(paths):
    rows = [('PATH ID', 'NODE ID', 'INTERFACE', 'STATUS')]
    for path in paths:
        path_id = str(path['id'])
        interfaces = path.get('interfaces') or []
        if not interfaces:
            rows.append((path_id, '-', '-', '-'))
        for interface in interfaces:
            rows.append((path_id, interface['node_id'], interface['interface'], interface.get('status') or '-'))
    print_table(rows)


def get_cluster_ping_nodes_policy():
    data = read_report_data('/cluster/ping-nodes-policy', dict)
    policy = data.get('policy')
    if not isinstance(policy, str) or not policy.strip():
        sys_exit_with_timestamp(f'Error: Unexpected cluster ping node policy from {node}')
    if json_output:
        return {'policy': policy}
    print_table([('PING NODE POLICY',), (policy,)])


def get_cluster_ping_node():
    endpoint = f'/cluster/ping-nodes/{quote(cluster_ping_address, safe="")}'
    target = read_report_data(endpoint, dict)
    if target.get('address') != cluster_ping_address:
        sys_exit_with_timestamp(f'Error: Unexpected monitored address from {node}')
    if json_output:
        return target
    print_cluster_ping_nodes([target])


def list_cluster_ping_nodes():
    monitored = read_report_data('/cluster/ping-nodes', list)
    if json_output:
        return monitored
    if not monitored:
        print(f'No cluster ping nodes reported by {node}.')
        return
    print_cluster_ping_nodes(monitored)


def print_cluster_ping_nodes(monitored):
    rows = [('ADDRESS', 'NODE STATUS')]
    for target in monitored:
        statuses = ', '.join(f'{entry["node_id"]}={entry["status"]}'
                             for entry in (target.get('statuses') or []))
        rows.append((target['address'], statuses or '-'))
    print_table(rows)


def get_cluster_ring():
    ring = read_report_data(f'/cluster/rings/{cluster_ring_id}', dict)
    if type(ring.get('id')) is not int or ring['id'] != cluster_ring_id:
        sys_exit_with_timestamp(f'Error: Unexpected cluster ring ID from {node}')
    if json_output:
        return ring
    print_cluster_rings([ring])


def list_cluster_rings():
    rings = read_report_data('/cluster/rings', list)
    if json_output:
        return rings
    if not rings:
        print(f'No cluster rings reported by {node}.')
        return
    print_cluster_rings(rings)


def print_cluster_rings(rings):
    rows = [('RING ID', 'STATUS', 'NODE INTERFACES')]
    for ring in rings:
        interfaces = ', '.join(f'{entry["node_id"]}={entry["interface"]}'
                               for entry in ring['interfaces'])
        rows.append((str(ring['id']), ring.get('status') or '-', interfaces or '-'))
    print_table(rows)


def get_cluster_node_status():
    endpoint = f'/cluster/nodes/{quote(cluster_node_id, safe="")}/cluster'
    return report_cluster_status(read_report_data(endpoint, dict), f'cluster node {cluster_node_id} on {node}', allow_missing_enabled=True)


def get_cluster_status():
    return report_cluster_status(read_report_data('/cluster', dict), node)


def report_cluster_status(data, location, *, allow_missing_enabled=False):
    status = data.get('status')
    enabled = data.get('enabled')
    if (not isinstance(status, str) or not status.strip() or
            (not isinstance(enabled, bool) and not (allow_missing_enabled and 'enabled' not in data))):
        sys_exit_with_timestamp(f'Error: Unexpected cluster status from {location}')
    if json_output:
        return {'status': status, 'enabled': enabled}
    labels = {True: 'yes', False: 'no', None: 'Unavailable'}
    print_table([('STATUS', 'ENABLED'), (status, labels[enabled])])


CLUSTER_RESOURCE_FIELDS = ('name', 'pool_id', 'node_id', 'status', 'managed')


def get_cluster_resource():
    resource = read_report_data(f'/cluster/resources/{quote(pool_name, safe="")}', dict)
    if resource.get('name') != pool_name:
        sys_exit_with_timestamp(f'Error: Unexpected cluster resource name from {node}')
    result = {field: resource.get(field) for field in CLUSTER_RESOURCE_FIELDS}
    if json_output:
        return result
    print_cluster_resources([result])


def list_cluster_resources():
    resources = read_report_data('/cluster/resources', list)
    result = [{field: resource.get(field) for field in CLUSTER_RESOURCE_FIELDS} for resource in resources]
    result.sort(key=lambda resource: (resource['name'] or '', str(resource['pool_id'] or '')))

    if json_output:
        return result
    if not result:
        print(f'No cluster resources reported by {node}.')
        return
    print_cluster_resources(result)


def print_cluster_resources(resources):
    rows = [('POOL', 'POOL ID', 'NODE ID', 'STATUS', 'MANAGED')]
    for resource in resources:
        details = tuple('-' if resource[field] in (None, '') else str(resource[field])
                        for field in CLUSTER_RESOURCE_FIELDS[:-1])
        managed = resource['managed']
        rows.append((*details, 'yes' if managed is True else 'no' if managed is False else '-'))
    print_table(rows)


def get_cluster_node():
    member = read_report_data(f'/cluster/nodes/{quote(cluster_node_id, safe="")}', dict)
    if member.get('id') != cluster_node_id:
        sys_exit_with_timestamp(f'Error: Unexpected cluster node ID from {node}')
    if json_output:
        return member
    print_cluster_nodes([member])


def list_cluster_nodes():
    members = read_report_data('/cluster/nodes', list)
    fields = ('id', 'hostname', 'address', 'status', 'reachable', 'localnode')
    result = [{field: member.get(field) for field in fields} for member in members]
    result.sort(key=lambda member: (member['hostname'] or '', member['id'] or ''))

    if json_output:
        return result
    if not result:
        print(f'No cluster nodes reported by {node}.')
        return
    print_cluster_nodes(result)


def print_cluster_nodes(members):
    rows = [('NODE ID', 'HOSTNAME', 'ADDRESS', 'STATUS', 'REACHABLE', 'LOCAL')]
    labels = {True: 'yes', False: 'no', None: '-'}
    for member in members:
        details = tuple(member.get(field) or '-' for field in ('id', 'hostname', 'address', 'status'))
        rows.append((*details, labels[member.get('reachable')], labels[member.get('localnode')]))
    print_table(rows)


def get_license_agreement():
    data = read_report_data('/product/license/agreement', dict)
    accepted = data.get('license_accepted', data.get('accepted'))
    if not isinstance(accepted, bool):
        sys_exit_with_timestamp(f'Error: Unexpected license agreement status from {node}')
    if json_output:
        return {'license_accepted': accepted}
    print_table([('LICENSE AGREEMENT',), ('accepted' if accepted else 'not accepted',)])


def list_license_extensions():
    data = read_report_data('/licenses/extensions', dict)
    extensions = []
    for entry in data.values():
        if not isinstance(entry, dict) or not isinstance(entry.get('type'), str):
            sys_exit_with_timestamp(f'Error: Unexpected license extension from {node}')
        value = entry.get('value')
        extensions.append({'type': entry['type'], 'value': None if value == 'None' else value})
    extensions.sort(key=lambda entry: (entry['type'], str(entry['value'])))

    if json_output:
        return extensions
    if not extensions:
        print(f'No license extensions on {node}.')
        return

    rows = [('TYPE', 'VALUE')]
    rows.extend((entry['type'], '-' if entry['value'] in (None, '') else str(entry['value']))
                for entry in extensions)
    print_table(rows)


def list_support_plans():
    data = read_report_data('/product/support_plans', dict)
    entries = data.get('entries')
    if not isinstance(entries, list) or any(not isinstance(plan, dict) for plan in entries):
        sys_exit_with_timestamp(f'Error: Unexpected support plan list from {node}')

    fields = ('plan_id', 'name', 'provider', 'start', 'end')
    plans = []
    for entry in entries:
        plan = {field: entry.get(field) for field in fields}
        for field in ('start', 'end'):
            timestamp = plan[field]
            if timestamp is None:
                continue
            try:
                plan[field] = datetime.datetime.fromtimestamp(timestamp, datetime.timezone.utc).isoformat()
            except (TypeError, ValueError, OverflowError, OSError):
                sys_exit_with_timestamp(f'Error: Invalid support plan {field} timestamp from {node}')
        plans.append(plan)

    if json_output:
        return plans
    if not plans:
        print(f'No support plans on {node}.')
        return

    rows = [('PLAN ID', 'NAME', 'PROVIDER', 'START (UTC)', 'END (UTC)')]
    rows.extend(tuple('-' if plan[field] in (None, '') else str(plan[field]) for field in fields)
                for plan in plans)
    print_table(rows)


def get_license_status():
    data = read_report_data('/product/life-time', dict)
    state = data.get('life_time_state')
    key_type = data.get('pk_type')
    days = data.get('life_time_days')
    if type(state) is not int:
        sys_exit_with_timestamp(f'Error: Unexpected license status from {node}')

    states = {
        0: 'unknown or no product key',
        1: 'trial not activated',
        2: 'trial activated',
        3: 'full license not activated',
        4: 'full license requires periodic refresh',
        5: 'full license activated',
    }
    license_type = {0: 'trial', 1: 'full'}.get(key_type, 'unknown') if type(key_type) is int else 'unknown'
    status = states.get(state, 'unknown')
    days_remaining = days if type(days) is int and days >= 0 else None
    if json_output:
        return {'license_type': license_type, 'status': status, 'state_code': state,
                'days_remaining': days_remaining}

    print_table([('LICENSE TYPE', 'ACTIVATION STATUS', 'STATE CODE', 'DAYS REMAINING'),
                 (license_type, status, str(state), '-' if days_remaining is None else str(days_remaining))])


def get_serial_number():
    product = read_report_data('/product', dict)
    serial = product.get('serial_number')
    if not isinstance(serial, str) or not serial.strip():
        sys_exit_with_timestamp(f'Error: Unexpected serial number from {node}')
    if json_output:
        return {'serial_number': serial}
    print_table([('SERIAL NUMBER',), (serial,)])


def get_product_version():
    product = read_report_data('/product', dict)
    version = product.get('header') or product.get('version_name')
    if not isinstance(version, str) or not version.strip():
        sys_exit_with_timestamp(f'Error: Unexpected product version from {node}')
    if json_output:
        return {'software_version': version}
    print_table([('PRODUCT VERSION',), (version,)])


def get_server_description():
    product = read_report_data('/product', dict)
    description = product.get('server_description')
    if not isinstance(description, str):
        sys_exit_with_timestamp(f'Error: Unexpected server description from {node}')
    if json_output:
        return {'server_description': description}

    rows = [('SERVER DESCRIPTION',)]
    rows.extend((line,) for line in (description or '-').splitlines())
    print_table(rows)


def get_server_name():
    product = read_report_data('/product', dict)
    name = product.get('server_name')
    if not isinstance(name, str):
        sys_exit_with_timestamp(f'Error: Unexpected server name from {node}')
    if json_output:
        return {'server_name': name}
    print_table([('SERVER NAME',), (name or '-',)])


def get_hostname():
    product = read_report_data('/product', dict)
    hostname = product.get('host_name')
    if not isinstance(hostname, str) or not hostname.strip():
        sys_exit_with_timestamp(f'Error: Unexpected host name from {node}')
    if json_output:
        return {'host_name': hostname}
    print_table([('HOST NAME',), (hostname,)])


def get_ntp_status():
    data = read_report_data('/time', dict)
    enabled = data.get('daemon')
    if not isinstance(enabled, bool):
        sys_exit_with_timestamp(f'Error: Unexpected NTP daemon status from {node}')
    if json_output:
        return {'enabled': enabled}
    print_table([('NTP STATUS',), ('enabled' if enabled else 'disabled',)])


def get_system_time():
    data = read_report_data('/time', dict)
    timestamp = data.get('timestamp')
    if type(timestamp) not in (int, float):
        sys_exit_with_timestamp(f'Error: Unexpected system timestamp from {node}')
    try:
        system_time = datetime.datetime.fromtimestamp(timestamp, datetime.timezone.utc).isoformat()
    except (ValueError, OverflowError, OSError):
        sys_exit_with_timestamp(f'Error: Invalid system timestamp from {node}')

    if json_output:
        return {'system_time': system_time}
    print_table([('SYSTEM TIME (UTC)',), (system_time,)])


def get_timezone():
    data = read_report_data('/time', dict)
    zone = data.get('timezone')
    if not isinstance(zone, str) or not zone:
        sys_exit_with_timestamp(f'Error: Unexpected time zone from {node}')
    if json_output:
        return {'timezone': zone}
    print_table([('TIME ZONE',), (zone,)])


def list_ntp_servers():
    return list_configured_servers('/time', 'NTP')


def list_configured_servers(endpoint, protocol):
    data = read_report_data(endpoint, dict)
    servers = data.get('servers')
    if not isinstance(servers, list) or any(not isinstance(server, str) for server in servers):
        sys_exit_with_timestamp(f'Error: Unexpected {protocol} server list from {node}')
    if json_output:
        return servers
    if not servers:
        print(f'No {protocol} servers configured on {node}.')
        return

    rows = [(f'{protocol} SERVER',)]
    rows.extend((server,) for server in servers)
    print_table(rows)


def list_network_routes():
    routes = read_report_data('/network/routing', list)
    fields = ('ip', 'netmask', 'gateway', 'interface')
    result = [{field: route.get(field) for field in fields} for route in routes]
    result.sort(key=lambda route: tuple(str(route[field] or '') for field in fields))

    if json_output:
        return result
    if not result:
        print(f'No configured static network routes on {node}.')
        return

    rows = [('DESTINATION', 'NETMASK', 'GATEWAY', 'INTERFACE')]
    rows.extend(tuple('-' if route[field] in (None, '') else str(route[field]) for field in fields)
                for route in result)
    print_table(rows)


def get_cluster_node_interface():
    node_path = f'/cluster/nodes/{quote(cluster_node_id, safe="")}'
    endpoint = f'{node_path}/interfaces/{quote(cluster_interface, safe="")}'
    interface = read_report_data(endpoint, dict)
    if interface.get('name') != cluster_interface:
        sys_exit_with_timestamp(f'Error: Unexpected interface name for cluster node {cluster_node_id} on {node}')
    if json_output:
        return interface

    rows = [('PROPERTY', 'VALUE')]
    for label, field in (('Interface', 'name'), ('Type', 'type'), ('IP address', 'address'),
                         ('Netmask', 'netmask'), ('MAC address', 'mac_address'), ('State', 'operational_state'),
                         ('Gateway', 'gateway'), ('Configuration', 'configuration'),
                         ('Negotiated speed (Mb/s)', 'negotiated_speed'), ('Duplex', 'duplex')):
        value = interface.get(field)
        rows.append((label, '-' if value in (None, '') else str(value)))
    print_table(rows)


def list_cluster_node_interfaces():
    endpoint = f'/cluster/nodes/{quote(cluster_node_id, safe="")}/interfaces'
    return report_network_interfaces(read_report_data(endpoint, list), f'cluster node {cluster_node_id}')


def list_network_interfaces():
    return report_network_interfaces(read_report_data('/network/interfaces', list), node)


def report_network_interfaces(interfaces, location):
    fields = ('name', 'type', 'address', 'netmask', 'mac_address', 'operational_state')
    result = [{field: interface.get(field) for field in fields}
              for interface in sorted(interfaces, key=lambda interface: interface['name'])]

    if json_output:
        return result
    if not result:
        print(f'No network interfaces on {location}.')
        return

    rows = [('INTERFACE', 'TYPE', 'ADDRESS', 'NETMASK', 'MAC ADDRESS', 'STATE')]
    for entry in result:
        rows.append(tuple('-' if entry[field] in (None, '') else str(entry[field]) for field in fields))
    print_table(rows)


def list_vips():
    result = []
    for pool in read_report_data('/pools', list):
        name = pool['name']
        endpoint = f'/pools/{quote(name, safe="")}/vips'
        for vip in read_report_data(endpoint, list):
            result.append({'pool': name, 'name': vip['name'], 'address': vip['address']})
    result.sort(key=lambda entry: (entry['pool'], entry['name'], entry['address']))

    if json_output:
        return result
    if not result:
        print(f'No virtual IP addresses on {node}.')
        return

    rows = [('POOL', 'VIP', 'ADDRESS')]
    rows.extend((entry['pool'], entry['name'], entry['address']) for entry in result)
    print_table(rows)


def list_iscsi_portals():
    result = []
    for pool in read_report_data('/pools', list):
        name = pool['name']
        path = f'/pools/{quote(name, safe="")}'
        targets = read_report_data(f'{path}/san/iscsi/targets', list)
        addresses = None
        for target in targets:
            binding = target.get('vip_allowed_portals')
            if not isinstance(binding, dict) or type(binding.get('enabled')) is not bool:
                sys_exit_with_timestamp(f'Error: Missing portal configuration for {name}/{target["name"]}')
            entry = {'pool': name, 'target': target['name']}
            if not binding['enabled']:
                result.append({**entry, 'binding': 'unrestricted', 'vip': None, 'address': None})
                continue

            assigned = binding.get('assigned_vips')
            if not isinstance(assigned, list):
                sys_exit_with_timestamp(f'Error: Unexpected portal configuration for {name}/{target["name"]}')
            if not assigned:
                result.append({**entry, 'binding': 'vip', 'vip': None, 'address': None})
                continue
            if addresses is None:
                addresses = {vip['name']: vip['address'] for vip in read_report_data(f'{path}/vips', list)}
            for vip in assigned:
                result.append({**entry, 'binding': 'vip', 'vip': vip, 'address': addresses.get(vip)})
    result.sort(key=lambda entry: (entry['pool'], entry['target'], entry['vip'] or ''))

    if json_output:
        return result
    if not result:
        print(f'No iSCSI portal bindings on {node}.')
        return

    rows = [('POOL', 'TARGET', 'BINDING', 'VIP', 'ADDRESS')]
    rows.extend((entry['pool'], entry['target'], entry['binding'], entry['vip'] or '-', entry['address'] or '-')
                for entry in result)
    print_table(rows)


def list_iscsi_sessions():
    endpoint = f'/pools/{quote(pool_name, safe="")}/san/iscsi/targets'
    scope = pool_name
    if target_name is not None:
        endpoint += f'/{quote(target_name, safe="")}'
        scope += f' / {target_name}'

    sessions = get(f'{endpoint}/sessions', api_version='v4')
    if error or not isinstance(sessions, list) or any(not isinstance(session, dict) for session in sessions):
        sys_exit_with_timestamp(f'Error: Could not list iSCSI sessions for {scope}: {error or "unexpected response"}')
    if json_output:
        return sessions
    if not sessions:
        print(f'No active iSCSI sessions for {scope}.')
        return

    rows = [('TARGET', 'INITIATOR', 'IP ADDRESS', 'SESSION ID', 'CONNECTION ID')]
    for session in sessions:
        values = (session.get(field) for field in ('target_name', 'initiator_name', 'ip', 'sid', 'cid'))
        rows.append(tuple(str(value) if value is not None and value != '' else '-' for value in values))
    print_table(rows)


def rollback_snapshot():
    collection = 'nas-volumes' if check_given_volume_name() == 'dataset' else 'volumes'
    resource = f'{pool_name}/{volume_name}'
    pool = quote(pool_name, safe='')
    volume = quote(volume_name, safe='')
    snapshot = quote(snapshot_name, safe='')
    endpoint = f'/pools/{pool}/{collection}/{volume}/snapshots'

    rollback_path = f'{endpoint}/{snapshot}/rollback'
    impact = get(rollback_path)
    if error or not isinstance(impact, dict) or any(
        type(impact.get(key)) is not int or impact[key] < 0 for key in ('snapshots', 'clones')
    ):
        sys_exit_with_timestamp(f'Error: Could not preview rollback of {resource}@{snapshot_name}: {error or "unexpected response"}')

    if rollback_confirmed:
        post(rollback_path, {'keep_shares': True} if collection == 'nas-volumes' else {})
        if error != '':
            sys_exit_with_timestamp(f'Error: Could not roll back {resource}@{snapshot_name}: {error or "no response"}')
        print_with_timestamp(f'Rollback accepted for {resource}@{snapshot_name}')
        return

    result = {
        'resource': resource,
        'snapshot': snapshot_name,
        'snapshots': impact['snapshots'],
        'clones': impact['clones'],
        'snapshot_names': None if impact['snapshots'] else [],
        'clone_names': None if impact['clones'] else [],
    }
    if type(impact.get('shares')) is int:
        result['shares'] = impact['shares']
    if not json_output:
        print(f'Rollback preview for {resource}@{snapshot_name}')
        print(f'API counts: {impact["snapshots"]} snapshot(s), {impact["clones"]} clone(s)')
        if 'shares' in result:
            print(f'API share count: {result["shares"]}')
    if not (impact['snapshots'] or impact['clones']):
        return result

    newer = newer_snapshot_names(endpoint, snapshot_name)
    if newer is None or len(newer) != impact['snapshots']:
        print('Snapshot and clone names could not be matched to the API counts.')
        return result

    result['snapshot_names'] = [f'{resource}@{name}' for name in newer]
    if newer and not json_output:
        print('Newer snapshots:')
        for name in result['snapshot_names']:
            print(f'  {name}')

    if impact['clones']:
        clones = set()
        for name in newer:
            entries = get(f'{endpoint}/{quote(name, safe="")}/clones')
            if error or not isinstance(entries, list) or any(
                not isinstance(item, dict) or not (item.get('full_name') or item.get('name')) for item in entries
            ):
                break
            clones.update(item.get('full_name') or item['name'] for item in entries)
        else:
            if len(clones) == impact['clones']:
                result['clone_names'] = sorted(clones)
                if not json_output:
                    print('Clones of newer snapshots:')
                    for name in result['clone_names']:
                        print(f'  {name}')
                return result
        print('Clone names could not be matched to the API count.')
    return result


def newer_snapshot_names(endpoint, target):
    result = get(endpoint)
    if error or not isinstance(result, dict) or not isinstance(result.get('entries'), list):
        return None
    try:
        order = {entry['name']: int(entry['createtxg']) for entry in result['entries']}
        target_txg = order[target]
    except (KeyError, TypeError, ValueError):
        return None
    return [name for name, txg in sorted(order.items(), key=lambda item: item[1]) if txg > target_txg]


def delete_volume():
    collection = 'nas-volumes' if check_given_volume_name() == 'dataset' else 'volumes'
    pool = quote(pool_name, safe='')
    volume = quote(volume_name, safe='')
    collection_path = f'/pools/{pool}/{collection}'
    endpoint = f'{collection_path}/{volume}'
    resource = f'{pool_name}/{volume_name}'

    snapshots = get(f'{endpoint}/snapshots')
    if error or not isinstance(snapshots, dict) or not isinstance(snapshots.get('entries'), list):
        sys_exit_with_timestamp(f'Error: Could not check snapshots for {resource}: {error or "unexpected response"}')
    if snapshots['entries'] or snapshots.get('results', 0):
        sys_exit_with_timestamp(f'Error: {resource} has snapshots; delete_volume requires a resource without snapshots')

    options = {'recursively_children': False, 'recursively_dependents': False, 'force_umount': False}
    delete(endpoint, options if collection == 'volumes' else {})
    if error:
        sys_exit_with_timestamp(f'Error: Could not delete {resource}: {error}')

    remaining = get(collection_path)
    if error or not isinstance(remaining, list):
        sys_exit_with_timestamp(f'Error: Could not verify deletion of {resource}: {error or "unexpected response"}')
    if any(item.get('name') in (volume_name, resource) for item in remaining):
        sys_exit_with_timestamp(f'Error: {resource} is still listed after deletion')
    print_with_timestamp(f'Deleted {resource}')


def command_processor():
    if json_output:
        with redirect_stdout(sys.stderr):
            result = dispatch_command()
        print(json.dumps(result, allow_nan=False))
    else:
        dispatch_command()


def dispatch_command():
    if not json_output:
        print()

    if action == 'generate_readme':
        generate_readme()

    elif action == 'clone':
        args_count = count_provided_args( pool_name, volume_name )   ## if both provided (not None), args_count must be equal 2
        if args_count < 2:
            sys_exit_with_timestamp(f"Error: clone command expects 2 arguments (pool, volume), {args_count} provided")
        vol_type = check_given_volume_name()
        delete_snapshot_and_clone( vol_type, ignore_error=True )
        create_new_backup_clone( vol_type )

    elif action == 'clone_existing_snapshot':
        args_count = count_provided_args( pool_name, volume_name, snapshot_name )   ## if all provided (not None), args_count must be equal 3
        if args_count < 3:
            sys_exit_with_timestamp(f"Error: clone_existing_snapshot command expects 3 arguments (pool, volume, snapshot), {args_count} provided")
        vol_type = check_given_volume_name()
        delete_clone_existing_snapshot( vol_type, ignore_error=True )
        create_existing_backup_clone( vol_type )

    elif action == 'delete_clone':
        args_count = count_provided_args( pool_name, volume_name )   ## if both provided (not None), args_count must be equal 2
        if args_count < 2:
            sys_exit_with_timestamp(f"Error: delete_clone command expects 2 arguments (pool, volume), {args_count} provided")
        vol_type = check_given_volume_name()
        delete_snapshot_and_clone( vol_type, ignore_error=True )

    elif action == 'delete_clones':
        args_count = count_provided_args( pool_name, volume_name )   ## if both provided (not None), args_count must be equal 2
        if args_count < 2:
            sys_exit_with_timestamp(f"Error: delete_clones command expects 2 arguments (pool, volume), {args_count} provided")
        vol_type = check_given_volume_name()
        delete_clones( vol_type )

    elif action == 'delete_snapshots':
        args_count = count_provided_args( pool_name, volume_name )   ## if both provided (not None), args_count must be equal 2
        if args_count < 2:
            sys_exit_with_timestamp(f"Error: delete_snapshots command expects 2 arguments (pool, volume), {args_count} provided")
        vol_type = check_given_volume_name()
        delete_snapshots( vol_type )

    elif action == 'delete_clone_existing_snapshot':
        args_count = count_provided_args( pool_name, volume_name, snapshot_name )   ## if all provided (not None), args_count must be equal 3
        if args_count < 3:
            sys_exit_with_timestamp(f"Error: delete_clone_existing_snapshot command expects 3 arguments (pool, volume, snapshot), {args_count} provided")
        vol_type = check_given_volume_name()
        delete_clone_existing_snapshot( vol_type, ignore_error=True )

    elif action == 'create_pool':
        ##args_count = count_provided_args( pool_name )
        read_jbods_and_create_pool()

    elif action == 'destroy_test_pool':
        ##args_count = count_provided_args( pool_name )
        destroy_test_pool(pool_name)

    elif action == 'export':
        args_count = count_provided_args( pool_name )   ## if all provided (not None), args_count must be equal 1
        if args_count < 1:
            sys_exit_with_timestamp(f"Error: export command expects pool name), {args_count} provided")
        export()

    elif action == 'scrub':
        scrub()

    elif action == 'initialize':
        initialize()

    elif action in ('get_destination_flag', 'set_destination_flag'):
        return destination_flag_command()

    elif action == 'list_odp_tasks':
        return list_odp_tasks()

    elif action == 'get_odp_task':
        return get_odp_task()

    elif action == 'create_odp_task':
        create_odp_task()

    elif action == 'modify_odp_task':
        modify_odp_task()

    elif action == 'delete_odp_task':
        delete_odp_task()

    elif action == 'set_odp_task_state':
        set_odp_task_state()

    elif action == 'restart_odp_tasks':
        restart_odp_tasks()

    elif action == 'disk_health':
        return disk_health()

    elif action == 'get_pool_vdev_disk':
        return get_pool_vdev_disk()

    elif action == 'list_pool_vdev_disks':
        return list_pool_vdev_disks()

    elif action == 'get_pool_vdev':
        return get_pool_vdev()

    elif action == 'list_pool_vdevs':
        return list_pool_vdevs()

    elif action == 'get_pool_disk':
        return get_pool_disk()

    elif action == 'list_pool_disks':
        return list_pool_disks()

    elif action == 'list_disks':
        return list_disks()

    elif action == 'get_pool_initialize_status':
        return get_pool_initialize_status()

    elif action == 'get_pool_trim_status':
        return get_pool_trim_status()

    elif action == 'get_pool_scrub_schedule':
        return get_pool_scrub_schedule()

    elif action == 'get_pool_multihost_status':
        return get_pool_multihost_status()
    elif action == 'get_pool_readonly_status':
        return get_pool_readonly_status()
    elif action == 'get_pool_failmode':
        return get_pool_failmode()
    elif action == 'get_pool_autoexpand_status':
        return get_pool_autoexpand_status()
    elif action == 'get_pool_expand_size':
        return get_pool_expand_size()
    elif action == 'get_pool_fragmentation':
        return get_pool_fragmentation()
    elif action == 'get_pool_capacity':
        return get_pool_capacity()

    elif action == 'get_pool_available_percent':
        return get_pool_available_percent()

    elif action == 'get_pool_usage_percent':
        return get_pool_usage_percent()

    elif action == 'get_pool_used':
        return get_pool_used()

    elif action == 'get_pool_available':
        return get_pool_available()

    elif action == 'get_pool_size':
        return get_pool_size()

    elif action == 'get_pool_health':
        return get_pool_health()

    elif action == 'get_pool_status':
        return get_pool_status()

    elif action == 'get_pool_operation':
        return get_pool_operation()

    elif action == 'get_pool_license_storage_capacity':
        return get_pool_license_storage_capacity()

    elif action == 'get_pool_sysvol_upgrade_status':
        return get_pool_sysvol_upgrade_status()

    elif action == 'get_pool_special_small_blocks':
        return get_pool_special_small_blocks()

    elif action == 'get_pool_import_status':
        return get_pool_import_status()

    elif action == 'get_pool_autoreplace_status':
        return get_pool_autoreplace_status()

    elif action == 'get_pool_dedup_status':
        return get_pool_dedup_status()

    elif action == 'get_pool_encryption_status':
        return get_pool_encryption_status()

    elif action == 'get_pool_iostats':
        return get_pool_iostats()

    elif action == 'get_pool_resilver_status':
        return get_pool_resilver_status()

    elif action == 'get_pool_scrub_status':
        return get_pool_scrub_status()

    elif action == 'get_pool':
        return get_pool()

    elif action == 'get_cluster_node_pool':
        return get_cluster_node_pool()

    elif action == 'list_cluster_node_pools':
        return list_cluster_node_pools()

    elif action == 'list_pools':
        return list_pools()

    elif action == 'list_shares':
        return list_shares()

    elif action == 'list_volumes':
        return list_volumes()

    elif action == 'list_iscsi_targets':
        return list_iscsi_targets()

    elif action == 'list_iscsi_luns':
        return list_iscsi_luns()

    elif action == 'get_cluster_node_fc_target':
        return get_cluster_node_fc_target()

    elif action == 'list_cluster_node_fc_targets':
        return list_cluster_node_fc_targets()

    elif action == 'list_fc_targets':
        return list_fc_targets()

    elif action == 'list_fc_groups':
        return list_fc_groups()

    elif action == 'list_fc_luns':
        return list_fc_luns()

    elif action == 'list_fc_initiators':
        return list_fc_initiators()

    elif action == 'list_iscsi_initiators':
        return list_iscsi_initiators()

    elif action == 'get_default_gateway':
        return get_default_gateway()

    elif action == 'list_cluster_shared_disks':
        return list_cluster_shared_disks()

    elif action == 'list_cluster_local_disks':
        return list_cluster_disks('local', 'local')

    elif action == 'list_cluster_remote_disks':
        return list_cluster_disks('iscsi', 'remote')

    elif action == 'get_cluster_remote_disk_path':
        return get_cluster_remote_disk_path()

    elif action == 'list_cluster_remote_disk_paths':
        return list_cluster_remote_disk_paths()

    elif action == 'get_cluster_ping_nodes_policy':
        return get_cluster_ping_nodes_policy()

    elif action == 'get_cluster_ping_node':
        return get_cluster_ping_node()

    elif action == 'list_cluster_ping_nodes':
        return list_cluster_ping_nodes()

    elif action == 'get_cluster_ring':
        return get_cluster_ring()

    elif action == 'list_cluster_rings':
        return list_cluster_rings()

    elif action == 'get_cluster_node_status':
        return get_cluster_node_status()

    elif action == 'get_cluster_status':
        return get_cluster_status()

    elif action == 'get_cluster_resource':
        return get_cluster_resource()

    elif action == 'list_cluster_resources':
        return list_cluster_resources()

    elif action == 'get_cluster_node':
        return get_cluster_node()

    elif action == 'list_cluster_nodes':
        return list_cluster_nodes()

    elif action == 'get_license_agreement':
        return get_license_agreement()

    elif action == 'list_license_extensions':
        return list_license_extensions()

    elif action == 'list_support_plans':
        return list_support_plans()

    elif action == 'get_license_status':
        return get_license_status()

    elif action == 'get_serial_number':
        return get_serial_number()

    elif action == 'get_product_version':
        return get_product_version()

    elif action == 'get_server_description':
        return get_server_description()

    elif action == 'get_server_name':
        return get_server_name()

    elif action == 'get_hostname':
        return get_hostname()

    elif action == 'get_ntp_status':
        return get_ntp_status()

    elif action == 'get_system_time':
        return get_system_time()

    elif action == 'get_timezone':
        return get_timezone()

    elif action == 'list_ntp_servers':
        return list_ntp_servers()

    elif action == 'list_dns_servers':
        return list_dns_servers()

    elif action == 'list_network_routes':
        return list_network_routes()

    elif action == 'get_cluster_node_interface':
        return get_cluster_node_interface()

    elif action == 'list_cluster_node_interfaces':
        return list_cluster_node_interfaces()

    elif action == 'list_network_interfaces':
        return list_network_interfaces()

    elif action == 'list_vips':
        return list_vips()

    elif action == 'list_iscsi_portals':
        return list_iscsi_portals()

    elif action == 'list_iscsi_sessions':
        return list_iscsi_sessions()

    elif action == 'set_scrub_scheduler':
        set_scrub_scheduler()

    elif action == 'create_snapshot':
        create_snapshot(check_given_volume_name(), name=snapshot_name)

    elif action == 'rollback_snapshot':
        return rollback_snapshot()

    elif action == 'delete_snapshot':
        delete_named_snapshot()

    elif action == 'delete_volume':
        delete_volume()

    elif action == 'create_volume':
        create_volume(storage_volume_type)
        if error:
            sys.exit(1)

    elif action == 'create_storage_resource':
        if zvols_per_target> 15:
            sys_exit_with_timestamp('Error: the zvols_per_target must be in range 1..15')

        args_count = count_provided_args( pool_name, volume_name, storage_type, size, sparse )   ## if all provided (not None), args_count must be equal 3
        if args_count < 5:
            sys_exit_with_timestamp(f"Error: create_storage_resource command expects (pool, volume, storage_type), {args_count} provided")
        if 'iqn' in target_name:
            if storage_volume_type != 'volume':
                sys_exit_with_timestamp('Error: inconsistent options.')
        create_storage_resource()

    elif action == 'attach_volume_to_iscsi_target':
        args_count = count_provided_args( pool_name, volume_name, target_name )   ## if all provided (not None), args_count must be equal 3
        if args_count < 3:
            sys_exit_with_timestamp(f"Error: attach command expects (pool, volume, target_name), {args_count} provided")
        attach_volume_to_iscsi_target()

    elif action == 'detach_volume_from_iscsi_target':
        args_count = count_provided_args( pool_name, volume_name, target_name )   ## if all provided (not None), args_count must be equal 3
        if args_count < 3:
            sys_exit_with_timestamp(f"Error: detach command expects (pool, volume, target_name), {args_count} provided")
        detach_volume_from_iscsi_target()

    elif action == 'detach_disk_from_pool':
        args_count = count_provided_args( pool_name, disk_wwn)   ## if all provided (not None), args_count must be equal 2
        if args_count < 2:
            sys_exit_with_timestamp(f"Error: detach command expects (pool, disk_wwn), {args_count} provided")
        detach_disk_from_pool()

    elif action == 'remove_disk_from_pool':
        args_count = count_provided_args( pool_name, disk_wwn)   ## if all provided (not None), args_count must be equal 2
        if args_count < 2:
            sys_exit_with_timestamp(f"Error: remove disk command expects (pool, disk_wwn), {args_count} provided")
        remove_disk_from_pool()

    elif action == 'add_read_cache_disk':
        args_count = count_provided_args( pool_name, disk_wwn)   ## if all provided (not None), args_count must be equal 2
        if args_count < 2:
            sys_exit_with_timestamp(f"Error: add read cache disk command expects (pool, disk_wwn), {args_count} provided")
        add_read_cache_disk(pool_name,disk_wwn)

    elif action == 'modify_volume':
        args_count = count_provided_args( pool_name, volume_name, sync )   ## if all provided (not None), args_count must be equal 3
        if volume_name == 'auto':
            sys_exit_with_timestamp('Error: modify_volume command expects volume name to be specified')
        if args_count < 3:
            sys_exit_with_timestamp(f"Error: modify_volume command expects (pool, volume, sync or new_size), {args_count} provided")
        vol_type = check_given_volume_name()
        modify_volume(vol_type)

    elif action == 'set_host':
        args_count = count_provided_args( host_name, server_name, server_description )   ## if all provided (not None), args_count must be equal 3 set_host
        if args_count not in (1,2,3):
            sys_exit_with_timestamp('Error: set_host command expects at least 1 of arguments: --host, --server, --description')
        set_host_server_name(host_name, server_name, server_description)

    elif action == 'set_time':
        args_count = count_provided_args( timezone, ntp, ntp_servers )
        if args_count not in (1,2,3):
            sys_exit_with_timestamp('Error: set_time command expects at least 1 of arguments: --timezone, --ntp, --ntp_servers')
        set_time(timezone, ntp, ntp_servers)

    elif action == 'network':
        args_count = count_provided_args( nic_name, new_ip_addr, new_mask, new_gw, new_dns )
        if args_count not in (2,3,4,5):
            sys_exit_with_timestamp('Error: network command expects at least 2 of arguments: --nic, --new_ip, --new_mask, --new_gw --new_dns or just --new_dns')
        network(nic_name, new_ip_addr, new_mask, new_gw, new_dns)

    elif action == 'create_bond':
        args_count = count_provided_args( bond_type, bond_nics, new_gw, new_dns )
        if args_count not in (2,3,4):
            sys_exit_with_timestamp('Error: create_bond command expects at least 2 of arguments: --bond_type, --bond_nics')
        create_bond(bond_type, bond_nics, new_gw, new_dns)

    elif action == 'delete_bond':
        args_count = count_provided_args( bond_type, bond_nics, new_gw, new_dns )
        if args_count not in (0,1,2):
            sys_exit_with_timestamp('Error: delete_bond command expects at least 2 of arguments: --bond_type, --bond_nics')
        delete_bond(nic_name)

    elif action == 'bind_cluster':
        if len(nodes) !=2:
            sys_exit_with_timestamp('Error: bind_cluster command expects exactly 2 IP addresses')
        bind_ip_addr = nodes[1]
        bind_cluster(bind_ip_addr)

    elif action == 'disconnect_cluster':
        if len(nodes) !=2:
            sys_exit_with_timestamp('Error: disconnect_cluster command expects exactly 2 IP addresses')
        bind_ip_addr = nodes[1]
        disconnect_cluster(bind_ip_addr)

    elif action == 'add_ring':
        if len(nodes) !=1:
            sys_exit_with_timestamp('Error: add_ring command expects exactly 1 IP address')
        args_count = count_provided_args( ring_nics )
        if args_count not in (1,):
            sys_exit_with_timestamp('Error: add_ring command expects --ring_nics')
        add_ring()

    elif action == 'set_ping_nodes':
        if len(ping_nodes) < 1:
            sys_exit_with_timestamp('Error: set_ping_nodes command expects at least 1 IP address')
        set_ping_nodes()

    elif action == 'set_mirror_path':
        if len(nodes) !=1:
            sys_exit_with_timestamp('Error: set_mirror_path command expects exactly 1 IP address')
        args_count = count_provided_args( mirror_nics )
        if args_count not in (1,):
            sys_exit_with_timestamp('Error: set_mirror_path command expects --mirror_nics')
        set_mirror_path()

    elif action == 'create_vip':
        if len(nodes) !=1:
            sys_exit_with_timestamp('Error: create_vip command expects exactly 1 node IP address')
        args_count = count_provided_args( pool_name, vip_name, vip_nics, vip_ip, vip_mask )
        if args_count not in (4,5):
            sys_exit_with_timestamp('Error: create_vip command expects arguments: --pool --vip_name --vip_nics --vip_ip --vip_mask')
        create_vip()

    elif action == 'start_cluster':
        start_cluster()

    elif action == 'stop_cluster':
        stop_cluster()

    elif action == 'move':
        args_count = count_provided_args( pool_name, delay )
        if args_count not in (1,2):
            sys_exit_with_timestamp('Error: move command expects pool name to be specified')
        move()

    elif action == 'info':
        if json_output:
            return json_node_reports(include_info=True)
        info()

    elif action == 'download_settings':
        download_settings()

    elif action == 'restore_settings':
        restore_settings()

    elif action == 'download_logs':
        download_logs()

    elif action == 'list_snapshots':
        if json_output:
            return json_node_reports()
        list_snapshots()

    elif action == 'activate':
        activate()

    elif action == 'import':
        import_pool()

    elif action == 'shutdown':
        reboot_nodes(shutdown=True)

    elif action == 'reboot':
        reboot_nodes()

    elif action == 'cli':
        set_cli()


## FACTORY DEFAULT BATCH SETUP FILES
factory_setup_files_content = dict(
    api_setup_single_node = """
#
# The '#' comments-out the rest of the line
# 
network     --nic eth0      --new_ip _node-a-ip-address_   --node _node-a-ip-address_  # SET ETH
network     --nic eth1      --new_ip:nic   --node _node-a-ip-address_  # SET ETH
network     --nic eth2      --new_ip:nic   --node _node-a-ip-address_  # SET ETH
network     --nic eth3      --new_ip:nic   --node _node-a-ip-address_  # SET ETH
network     --nic eth4      --new_ip:nic   --node _node-a-ip-address_  # SET ETH
network     --nic eth5      --new_ip:nic   --node _node-a-ip-address_  # SET ETH
# network   --nic eth6      --new_ip:nic   --node _node-a-ip-address_
# network   --nic eth7      --new_ip:nic   --node _node-a-ip-address_
# network   --nic eth8      --new_ip:nic   --node _node-a-ip-address_
# network   --nic eth9      --new_ip:nic   --node _node-a-ip-address_
# network   --nic eth10     --new_ip:nic   --node _node-a-ip-address_
# network   --nic eth11     --new_ip:nic   --node _node-a-ip-address_

create_bond --bond_nics eth0 eth1 --new_ip:bond --bond_type active-backup --new_gw 192.168.0.1 --new_dns 192.168.0.1 --node _node-a-ip-address_

# CREATE BOND: mirror path: active-backup or balance-rr (round-robin)
create_bond --bond_nics eth4 eth5 --new_ip:bond --bond_type active-backup --node _node-a-ip-address_

set_host --host node-80-ha00 --server node-80-ha00 --node _node-a-ip-address_           # SET HOST & SERVER
set_time --timezone Europe/Berlin                  --node _node-a-ip-address_           # SET TIME
#   set_time  --timezone America/New_York              --node _node-a-ip-address_       # SET TIME
#   set_time  --timezone America/Chicago               --node _node-a-ip-address_       # SET TIME
#   set_time  --timezone America/Los_Angeles           --node _node-a-ip-address_       # SET TIME
#   set_time  --timezone Europe/London                 --node _node-a-ip-address_       # SET TIME
#   set_time  --timezone Asia/Tokyo                    --node _node-a-ip-address_       # SET TIME
#   set_time  --timezone Asia/Taipei                   --node _node-a-ip-address_       # SET TIME
#   set_time  --timezone Europe/Moscow                 --node _node-a-ip-address_       # SET TIME
#   set_time  --timezone Europe/Amsterdam              --node _node-a-ip-address_       # SET TIME

info                                               --node _node-a-ip-address_           # PRINT SYSTEM INFO
list_snapshots                                     --node _node-a-ip-address_           # PRINT ONLY SNAPSHOT INFO
activate                                 --online  --node _node-a-ip-address_           # PRODUCT ACTIVATION
""",
    api_setup_cluster = """
# The '#' comments-out the rest of the line

bind_cluster     --nodes _node-a-ip-address_ _node-b-ip-address_

add_ring         --ring_nics bond1 bond1                 --node _node-a-ip-address_

set_ping_nodes   --ping_nodes 192.168.0.30 192.168.0.40  --node _node-a-ip-address_

set_mirror_path  --mirror_nics bond1 bond1               --node _node-a-ip-address_

start_cluster                                            --node _node-a-ip-address_

create_pool --pool Pool-0 --vdevs 1 --vdev mirror --vdev_disks 4 --tolerance 20GB --node _node-a-ip-address_
create_pool --pool Pool-1 --vdevs 1 --vdev mirror --vdev_disks 4 --tolerance 20GB --node _node-a-ip-address_

set_scrub_scheduler             --node _node-a-ip-address_

create_vip --pool Pool-0 --vip_name vip21 --vip_ip 192.168.21.100 --vip_nics eth2 eth2 --node _node-a-ip-address_
create_vip --pool Pool-0 --vip_name vip31 --vip_ip 192.168.31.100 --vip_nics eth3 eth3 --node _node-a-ip-address_
create_vip --pool Pool-1 --vip_name vip22 --vip_ip 192.168.22.100 --vip_nics eth2 eth2 --node _node-a-ip-address_
create_vip --pool Pool-1 --vip_name vip32 --vip_ip 192.168.32.100 --vip_nics eth3 eth3 --node _node-a-ip-address_

create_storage_resource --pool Pool-0 --storage_type iscsi   --quantity 2 --start_with 100 --increment 100 --zvols_per_target 2 --node _node-a-ip-address_
create_storage_resource --pool Pool-0 --storage_type smb nfs --quantity 2 --start_with 100 --increment 100 --node _node-a-ip-address_

scrub                           --node _node-a-ip-address_

move            --pool Pool-1   --node _node-a-ip-address_
""",
    api_test_cluster = """
#   The '#' comments-out the rest of the line
scrub                                  --node _node-a-ip-address_    # scrub all
reboot    --force      --delay 10      --node _node-a-ip-address_    # reboot node-a
reboot    --force      --delay 10      --node _node-b-ip-address_    # reboot node-b
scrub                                  --node _node-a-ip-address_    # scrub all
reboot                 --delay 10      --node _node-a-ip-address_    # reboot node-a
reboot                 --delay 10      --node _node-b-ip-address_    # reboot node-b
scrub                                  --node _node-a-ip-address_    # scrub all

move      --delay 15   --pool Pool-0   --node _node-a-ip-address_    # move
move      --delay 15   --pool Pool-1   --node _node-a-ip-address_    # move

move      --delay 15   --pool Pool-0   --node _node-a-ip-address_    # move
move      --delay 15   --pool Pool-1   --node _node-a-ip-address_    # move

reboot    --force      --delay 10      --node _node-a-ip-address_    # reboot node-a
reboot    --force      --delay 10      --node _node-b-ip-address_    # reboot node-b
scrub                                  --node _node-a-ip-address_    # scrub all

move      --delay 15   --pool Pool-1   --node _node-a-ip-address_    # move
scrub                                  --node _node-a-ip-address_    # scrub all
""")


def main() :

    global nodes

    if 'batch_setup' in action:
        for setup_file in setup_files:
            with setup_file as f:
                for line in f.readlines():
                    line = line.split('#')[0].strip()
                    if line and line.split()[0] in commands.choices:
                        get_args(line)
                        command_processor()
    elif 'create_factory_setup_files' in action:
        trigger = True                      # to produce 2 files of "api_setup_single_node"
        if len(nodes)==1:
            nodes = nodes + nodes           # fake second node if missing in cli for simpler code
            factory_files_names = factory_setup_files_content.keys()
        else:
            factory_files_names = list(factory_setup_files_content.keys()) + ['api_setup_single_node']
        for factory_file_name in factory_files_names:
            if 'api_setup_single_node' in factory_file_name:
                current_node = nodes[0] if trigger else nodes[1]
                content = factory_setup_files_content[factory_file_name].replace('_node-a-ip-address_',current_node)
                ending = current_node.split('.')[-1]
                host_server_name = f"node-{ending}-ha00"
                content = content.replace('node-80-ha00',host_server_name)
                for i in range(content.count('--new_ip:nic')):
                    _current_node = current_node.replace('0.',str(i+1)+'.')
                    content = content.replace('--new_ip:nic','--new_ip '+_current_node,1)
                ## numbers of first nics in --bond_nics
                first_nics_number_of_bonds = [item.split()[0].strip().strip('eth') for item in content.split('--bond_nics') if item.strip().startswith('eth')]
                for i in first_nics_number_of_bonds:
                    _current_node = current_node.replace('0.',str(i)+'.')
                    content = content.replace('--new_ip:bond','--new_ip '+_current_node,1)
                if new_gw:
                    content = content.replace('--new_gw 192.168.0.1','--new_gw ' + new_gw)
                if new_dns:
                    content = content.replace('--new_dns 192.168.0.1','--new_dns ' + ' '.join(new_dns))
                trigger = False
            else:
                current_node = nodes[0]
                content = factory_setup_files_content[factory_file_name].replace('_node-a-ip-address_',current_node)
                if nodes[0] != nodes[1]:    # replace the second ip
                    content = content.replace('_node-b-ip-address_',nodes[1])
                else:
                    content = content.replace('_node-b-ip-address_',nodes[0])
                if ping_nodes:
                    content = content.replace('192.168.0.30 192.168.0.40',' '.join(ping_nodes))
                if mirror_nics:   ## same for mirror_nics & ring_nics if ring_nics not specified
                    content = content.replace('--mirror_nics bond1 bond1', '--mirror_nics ' + ' '.join(mirror_nics))
                    content = content.replace('--ring_nics bond1 bond1', '--ring_nics ' + ' '.join(mirror_nics))
                if ring_nics:
                    content = content.replace('--ring_nics bond1 bond1', '--ring_nics ' + ' '.join(ring_nics))
            ending = current_node.split('.')[-1]
            file_name =  f"{factory_file_name}_{ending}.txt"
            with open(file_name,'w',encoding='utf-8') as f:
                f.write(content)
                print_with_timestamp(f"{file_name}\twritten into current directory")
    else:
        command_processor()


def print_help_item(item):
    title = ''
    next_help_item_line = None
    found= False
    for line in parser.epilog.splitlines():
        starts_with_number = line.split('.')[0].strip().isdigit()
        if f'%(prog)s {item} ' in line:
            found= True
        if starts_with_number and found:
            next_help_item_line = line
            if title not in line.split(END)[0].split(BOLD)[1]:
                break
        if starts_with_number and not found:
            first_help_item_line = line
            title = line.split(END)[0].split(BOLD)[1]
    found=False
    print()
    for line in parser.epilog.splitlines():
        if next_help_item_line and (next_help_item_line in line) or ('########' in line):
            break
        if not found and first_help_item_line in line:
            found = True
        if found and len(line)>0:
            if line.split('.')[0].strip().isdigit():
                line = '   ' + line.split('.')[1]
            line = line.replace('%(prog)s','    jdss-api-tools')
            print(line)


def nice_print(a_list,html=None):
    nice_txt = ''
    for i, item in enumerate(a_list):
        if (i + 1) % 3:
            nice_txt += f"{item:30}\t"
        else:
            nice_txt += f"{item}\n"
    return f"<pre>{nice_txt}</pre>" if html else nice_txt


def generate_readme():
    path = os.path.abspath(os.path.join(directory, 'README.md'))
    content = ' ![Project Icon](JovianDSS-Logo.png)' + parser.epilog.replace(
        LG+'jdss-api-tools', '# jdss-api-tools').replace(
        BOLD, '<b>').replace(
        END, '</b>').replace(
        LG+'%(prog)s', '    jdss-api-tools.exe').replace(
        LG, ' ').replace(
        ENDF, '').replace(
        nice_print(commands.choices), nice_print(commands.choices, 'html'))
    try:
        with open(path, 'w', encoding='utf-8') as file:
            file.write(content)
    except OSError as exc:
        sys_exit_with_timestamp(f'Error: Could not write {path}: {exc}')
    print_with_timestamp(f'Generated {path}')


if __name__ == '__main__':

    init()          ## colorama
    get_args()      ## args


    try:
        main()
    except KeyboardInterrupt:
        sys_exit('Interrupted             ')
    if not json_output:
        print()
