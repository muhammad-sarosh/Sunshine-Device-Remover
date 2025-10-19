import platform
import json
import os
import argparse
from types import SimpleNamespace

def get_state_file(config):
    system = platform.system()
    if system == "Windows":
        state_file = config.state_file_windows
    elif system == "Linux":
        state_file = config.state_file_linux
    else:
        print('Unsupported system')
        return False
    
    if not state_file:
        print('Either the state file itself or the state file variable(s) for the current system is empty')
        return
    if not os.path.exists(state_file):
        print('Invalid state file path')
        return False
    
    return state_file

def delete(config, device_to_del=None):
    state_file = get_state_file(config=config)
    if not state_file:
        return
    try:
        with open(state_file, 'r') as f:
            data = json.load(f)
        if data:
            devices_list = data['root']['named_devices']
            if len(devices_list) == 0:
                print('No devices to delete')
                return
            if device_to_del:
                new_devices_list = [device for device in devices_list if device['name'] != device_to_del]
                if new_devices_list == devices_list:
                    print('Device not found')
                    return
            else:
                new_devices_list = [device for device in devices_list if device['name'] in config.exclude]
                if new_devices_list == devices_list:
                    print('No devices to delete')
                    return
            data['root']['named_devices'] = new_devices_list
            
            with open(state_file, 'w') as f2:
                json.dump(data, f2, indent=4)
    except Exception as e:
        print(f'ERROR: {e}')
    print('Successfully deleted')

def list(config):
    state_file = get_state_file(config=config)
    if not state_file:
        return
    try:
        with open(state_file, 'r') as f:
            data = json.load(f)
        if data:
            devices_list = data['root']['named_devices']
            if len(devices_list) == 0:
                print('No devices found')
                return
            print('\033[1mDevices\033[0m')
            for count, device in enumerate(devices_list, 1):
                print(f'{count}: {device['name']}')
                
    except Exception as e:
        print(f'ERROR: {e}')


# Main
config = SimpleNamespace(
    exclude = [],
    state_file_windows = r'',
    state_file_linux = r''
)

parser = argparse.ArgumentParser(description="Delete devices from Sunshine state file.")
group = parser.add_mutually_exclusive_group(required=True)
group.add_argument('--device', type=str, help='Name of the device to delete')
group.add_argument('--all', action='store_true', help='Delete all devices except excluded ones')
group.add_argument('--list', action='store_true', help='List all devices')

args = parser.parse_args()

if args.device:
    delete(config=config, device_to_del=args.device)
elif args.all:
    delete(config=config)
elif args.list:
    list(config=config)