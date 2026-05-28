#!/usr/bin/env python3
"""Smoke tests for basic endpoints. Run this after starting the server locally."""
import requests
import json

BASE = 'http://localhost:5001/api'

errors = []

def check_config():
    try:
        r = requests.get(f"{BASE}/config", timeout=5)
        if r.status_code != 200:
            errors.append(('config', r.status_code, r.text))
        else:
            print('config OK')
    except Exception as e:
        errors.append(('config', 'exception', str(e)))

def check_empleados():
    try:
        r = requests.get(f"{BASE}/empleados", timeout=5)
        if r.status_code != 200:
            errors.append(('empleados', r.status_code, r.text))
        else:
            print('empleados OK')
    except Exception as e:
        errors.append(('empleados', 'exception', str(e)))

def check_inventario():
    try:
        r = requests.get(f"{BASE}/inventario/listar", timeout=5)
        if r.status_code != 200:
            errors.append(('inventario', r.status_code, r.text))
        else:
            print('inventario OK')
    except Exception as e:
        errors.append(('inventario', 'exception', str(e)))

def check_ventas():
    try:
        r = requests.get(f"{BASE}/ventas", timeout=5)
        if r.status_code != 200:
            errors.append(('ventas', r.status_code, r.text))
        else:
            print('ventas OK')
    except Exception as e:
        errors.append(('ventas', 'exception', str(e)))

def check_checkin():
    try:
        payload = {"cliente":{"nombre":"Prueba","telefono":"000"},"equipo":{"descripcion":"Test"},"diagnostico_inicial":"OK","presupuesto":0}
        r = requests.post(f"{BASE}/reparaciones/checkin", json=payload, timeout=10)
        if r.status_code not in (200,201):
            errors.append(('checkin', r.status_code, r.text))
        else:
            j = r.json()
            if 'ticket' in j:
                print('checkin OK')
            else:
                errors.append(('checkin', 'no_ticket', j))
    except Exception as e:
        errors.append(('checkin', 'exception', str(e)))

if __name__ == '__main__':
    print('Running smoke tests against', BASE)
    check_config()
    check_empleados()
    check_inventario()
    check_ventas()
    check_checkin()
    if errors:
        print('\nErrors found:')
        for e in errors:
            print(e)
    else:
        print('\nAll smoke tests passed')
