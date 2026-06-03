import tkinter as tk
from tkinter import scrolledtext
import socket
import requests
import threading
from concurrent.futures import ThreadPoolExecutor

# قاعدة بيانات مصغرة للثغرات والخدمات
VULN_DATABASE = {
    "OpenSSH_6.6.1": "🚨 CVE-2016-6210 (User Enumeration) & RCE Risks.",
    "Apache/2.4.7": "⚠️ CVE-2014-0226 (DoS) & Buffer Overflow.",
    "nginx/1.4.6": "⚠️ Vulnerable to CVE-2014-3616.",
}

PORT_SERVICES = {
    21: "FTP", 22: "SSH", 80: "HTTP", 139: "NetBIOS",
    443: "HTTPS", 445: "SMB", 3306: "MySQL", 8080: "HTTP-Proxy"
}

def scan_single_port(target_ip, port, txt_ports):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.3)  # وقت قصير جداً باش يزرب الفحص
    result = s.connect_ex((target_ip, port))
    service = PORT_SERVICES.get(port, "Unknown")
    
    if result == 0:
        # كيدخل يكتب النتيجة نيشان فـ الخانة بشكل آمن
        txt_ports.insert(tk.END, f"■ Port {port:<5} | {service:<10} ", "port_num")
        txt_ports.insert(tk.END, "[ OPEN ]\n", "open_style")
        
        try:
            s.send(b"HEAD / HTTP/1.0\r\n\r\n")
            banner = s.recv(1024).decode().strip()
            if banner:
                txt_ports.insert(tk.END, f"  ↳ Version: {banner[:55]}...\n", "version_style")
                for version, info in VULN_DATABASE.items():
                    if version in banner:
                        txt_ports.insert(tk.END, f"    [VULN] {info}\n", "vuln_style")
        except:
            pass
        txt_ports.insert(tk.END, "─" * 45 + "\n", "separator")
        txt_ports.see(tk.END)
    s.close()

def run_fast_universal_scan(target_ip, target_url, port_input, txt_ports, txt_web):
    txt_ports.delete('1.0', tk.END)
    txt_web.delete('1.0', tk.END)
    
    # تحديد نطاق البورتات
    raw_ports = port_input.strip()
    if raw_ports.lower() == "all":
        ports = range(1, 65536)
    elif "," in raw_ports:
        try:
            ports = [int(p.strip()) for p in raw_ports.split(",")]
        except:
            ports = [21, 22, 80, 443]
    else:
        try:
            ports = [int(raw_ports)]
        except:
            ports = [21, 22, 80, 443]

    # تشغيل الفحص المتوازي (Multi-threading) عبر الـ ThreadPoolExecutor باش يطير فـ السرعة
    # max_workers=100 كتعني 100 بورت كيتفحصو فـ نفس الدقيقة
    with ThreadPoolExecutor(max_workers=100) as executor:
        for port in ports:
            executor.submit(scan_single_port, target_ip, port, txt_ports)
        
    # 2. فحص الـ Web Paths السريع
    sensitive_paths = ["admin/", ".env", "robots.txt", "config.php"]
    for path in sensitive_paths:
        url = f"{target_url.rstrip('/')}/{path}"
        try:
            response = requests.get(url, timeout=0.8, allow_redirects=False)
            if response.status_code == 200:
                txt_web.insert(tk.END, f"📁 /{path:<12} ", "path_style")
                txt_web.insert(tk.END, "[ FOUND (200 OK) ]\n", "found_style")
        except:
            pass
        txt_web.see(tk.END)

def start_thread():
    ip = entry_ip.get()
    url = entry_url.get()
    port_choice = entry_ports.get()
    t = threading.Thread(target=run_fast_universal_scan, args=(ip, url, port_choice, txt_ports_output, txt_web_output))
    t.start()

# --- بناء الواجهة الرسومية ---
window = tk.Tk()
window.title("Fast Universal Dashboard v5.0")
window.geometry("850x680")
window.configure(bg="#111111")

lbl_title = tk.Label(window, text="🎯 UNIVERSAL CYBER DASHBOARD", font=("Courier", 16, "bold"), fg="#00ff00", bg="#111111")
lbl_title.pack(pady=15)

frame_inputs = tk.Frame(window, bg="#111111")
frame_inputs.pack(pady=5)

tk.Label(frame_inputs, text="IP:", fg="white", bg="#111111").grid(row=0, column=0, padx=5)
entry_ip = tk.Entry(frame_inputs, width=15, font=("Courier", 11), bg="#222222", fg="white")
entry_ip.insert(0, "scanme.nmap.org")
entry_ip.grid(row=0, column=1, padx=5)

tk.Label(frame_inputs, text="URL:", fg="white", bg="#111111").grid(row=0, column=2, padx=5)
entry_url = tk.Entry(frame_inputs, width=22, font=("Courier", 11), bg="#222222", fg="white")
entry_url.insert(0, "http://scanme.nmap.org")
entry_url.grid(row=0, column=3, padx=5)

tk.Label(frame_inputs, text="Ports:", fg="#ffb74d", bg="#111111").grid(row=0, column=4, padx=5)
entry_ports = tk.Entry(frame_inputs, width=15, font=("Courier", 11), bg="#222222", fg="#ffb74d")
entry_ports.insert(0, "21,22,80,443")
entry_ports.grid(row=0, column=5, padx=5)

btn_scan = tk.Button(window, text="⚡ LAUNCH SCAN", font=("Courier", 11, "bold"), bg="#b71c1c", fg="white", width=25, command=start_thread)
btn_scan.pack(pady=15)

frame_results = tk.Frame(window, bg="#111111")
frame_results.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)

frame_left = tk.Frame(frame_results, bg="#111111")
frame_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
tk.Label(frame_left, text="🔌 PORTS, VERSIONS & VULNS", fg="#00ff00", bg="#111111", font=("Courier", 10, "bold")).pack(anchor="w")
txt_ports_output = scrolledtext.ScrolledText(frame_left, width=48, height=22, bg="#050505", fg="white", font=("Courier", 10))
txt_ports_output.pack(fill=tk.BOTH, expand=True, pady=5)

frame_right = tk.Frame(frame_results, bg="#111111")
frame_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
tk.Label(frame_right, text="📂 WEB DIRECTORY SCAN", fg="#00ff00", bg="#111111", font=("Courier", 10, "bold")).pack(anchor="w")
txt_web_output = scrolledtext.ScrolledText(frame_right, width=32, height=22, bg="#050505", fg="white", font=("Courier", 10))
txt_web_output.pack(fill=tk.BOTH, expand=True, pady=5)

# ستايلات الألوان والنظرة الخاطفة
txt_ports_output.tag_config("port_num", foreground="#64b5f6", font=("Courier", 10, "bold"))
txt_ports_output.tag_config("open_style", foreground="#00ff00")
txt_ports_output.tag_config("version_style", foreground="#b0bec5")
txt_ports_output.tag_config("vuln_style", foreground="#ff3333", font=("Courier", 10, "bold"))
txt_ports_output.tag_config("separator", foreground="#333333")
txt_web_output.tag_config("path_style", foreground="#fff176")
txt_web_output.tag_config("found_style", foreground="#ff3333", font=("Courier", 10, "bold"))

window.mainloop()