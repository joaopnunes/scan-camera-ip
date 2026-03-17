# 📡 SCAN-CAMERA-IP

Ferramenta CLI em Python para descoberta automática de câmeras IP em redes locais, utilizando técnicas de **port scanning** e **ONVIF discovery**.

---

## ⚙️ Funcionalidades

* 🔍 Scan automático da rede local (/24)
* 📡 Descoberta de dispositivos via protocolo ONVIF
* 🚪 Verificação de portas comuns em câmeras IP
* ⚡ Multithreading para alta performance
* 🧠 Classificação inteligente de dispositivos

---

## 🧰 Tecnologias

* Python 3
* Sockets
* Threading
* Queue
* IPAddress

---

## 🚀 Instalação

```bash
git clone https://github.com/seuuser/scan-camera-ip.git
cd scan-camera-ip
pip install -r requirements.txt
```

---

## ▶️ Uso

```bash
python3 scan.py
```


---


## 📸 Preview

![Preview](screenshot.png)



---

## 📊 Exemplo de saída

```
[+] Dispositivo encontrado: 192.168.0.15
    • ONVIF: ATIVO
    • Portas abertas:
        - 554 (RTSP)
        - 8000 (Hikvision SDK)
    ✔ Classificação: PROVÁVEL IP CAMERA
```

---

## ⚠️ Aviso Legal

Esta ferramenta foi desenvolvida para:

* Testes em ambientes próprios
* Laboratórios de estudo
* Pentest autorizado

❌ O uso em redes sem autorização pode ser ilegal.

---

## 📌 Possíveis melhorias

* Exportação em JSON/CSV
* Interface Web (Flask)
* Integração com Nmap
* Fingerprint de fabricantes

---

## 👨‍💻 Autor

joaopnunes

---

## 📜 Licença

MIT License
