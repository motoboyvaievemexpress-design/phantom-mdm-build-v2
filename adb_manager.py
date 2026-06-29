import subprocess
import re

class ADBManager:
    @staticmethod
    def run_command(command):
        try:
            result = subprocess.run(command, capture_output=True, text=True, shell=True)
            return result.stdout.strip(), result.stderr.strip()
        except Exception as e:
            return "", str(e)

    def get_devices(self):
        stdout, _ = self.run_command("adb devices")
        lines = stdout.splitlines()[1:]
        devices = []
        for line in lines:
            if line.strip():
                parts = line.split()
                if len(parts) >= 2:
                    serial = parts[0]
                    status = parts[1]
                    devices.append({"serial": serial, "status": status})
        return devices

    def get_device_info(self, serial):
        info = {"serial": serial}
        info["brand"], _ = self.run_command(f"adb -s {serial} shell getprop ro.product.brand")
        info["model"], _ = self.run_command(f"adb -s {serial} shell getprop ro.product.model")
        info["android_version"], _ = self.run_command(f"adb -s {serial} shell getprop ro.build.version.release")
        info["security_patch"], _ = self.run_command(f"adb -s {serial} shell getprop ro.build.version.security_patch")
        info["cpu_abi"], _ = self.run_command(f"adb -s {serial} shell getprop ro.product.cpu.abi")
        
        # Check management mode
        dpm_status, _ = self.run_command(f"adb -s {serial} shell dpm list-owners")
        if "PHANTOM" in dpm_status:
            info["mode"] = "Device Owner (PHANTOM)"
        elif dpm_status.strip():
            info["mode"] = "Device Owner (Other)"
        else:
            info["mode"] = "ADB Only / Device Admin"
            
        return info

    def apply_dns(self, serial, dns_hostname):
        if dns_hostname == "off":
            cmd = f"adb -s {serial} shell settings put global private_dns_mode off"
        else:
            cmd = f"adb -s {serial} shell settings put global private_dns_mode hostname && " \
                  f"adb -s {serial} shell settings put global private_dns_specifier {dns_hostname}"
        return self.run_command(cmd)

    def list_packages(self, serial):
        stdout, _ = self.run_command(f"adb -s {serial} shell pm list packages")
        return [line.replace("package:", "") for line in stdout.splitlines()]

    def toggle_app(self, serial, package, enable=True):
        if enable:
            cmd = f"adb -s {serial} shell pm enable {package}"
        else:
            cmd = f"adb -s {serial} shell pm disable-user --user 0 {package}"
        return self.run_command(cmd)
