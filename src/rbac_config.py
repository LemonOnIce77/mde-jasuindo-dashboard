ROLES = {
    "MGT - Manajemen / Direksi (Executive Sponsor)": {
        "code": "MGT",
        "clearance": "Executive / Full Read Analytics",
        "permissions": {
            "Customer": "R", "Product": "R", "Sales Order": "R",
            "Work Order": "R", "Inventory": "R", "Delivery": "R",
            "Invoice": "R", "File Desain": "R", "Audit Log": "R"
        }
    },
    "SAL - Bagian Sales": {
        "code": "SAL",
        "clearance": "Confidential (Sales Domain)",
        "permissions": {
            "Customer": "CRU", "Product": "R", "Sales Order": "CRU",
            "Work Order": "R", "Inventory": "R", "Delivery": "R",
            "Invoice": "R", "File Desain": "R*", "Audit Log": "-"
        }
    },
    "PPC - PPIC / Produksi": {
        "code": "PPC",
        "clearance": "Restricted (Production & Design)",
        "permissions": {
            "Customer": "R", "Product": "CRU", "Sales Order": "R",
            "Work Order": "CRU", "Inventory": "R", "Delivery": "R",
            "Invoice": "-", "File Desain": "CRU", "Audit Log": "-"
        }
    },
    "GDG - Bagian Gudang": {
        "code": "GDG",
        "clearance": "Internal (Warehouse Domain)",
        "permissions": {
            "Customer": "-", "Product": "R", "Sales Order": "-",
            "Work Order": "R", "Inventory": "CRU", "Delivery": "R",
            "Invoice": "-", "File Desain": "-", "Audit Log": "-"
        }
    },
    "DST - Bagian Distribusi": {
        "code": "DST",
        "clearance": "Internal (Logistics Domain)",
        "permissions": {
            "Customer": "R*", "Product": "R", "Sales Order": "R",
            "Work Order": "-", "Inventory": "R", "Delivery": "CRU",
            "Invoice": "R", "File Desain": "R*", "Audit Log": "-"
        }
    },
    "KEU - Bagian Keuangan": {
        "code": "KEU",
        "clearance": "Confidential (Finance Domain)",
        "permissions": {
            "Customer": "R", "Product": "R", "Sales Order": "R",
            "Work Order": "-", "Inventory": "R", "Delivery": "R",
            "Invoice": "CRU", "File Desain": "-", "Audit Log": "-"
        }
    },
    "IT - Data Custodian / DBA": {
        "code": "IT",
        "clearance": "Infrastructure & Audit Clearance",
        "permissions": {
            "Customer": "R*", "Product": "R*", "Sales Order": "R*",
            "Work Order": "R*", "Inventory": "R*", "Delivery": "R*",
            "Invoice": "R*", "File Desain": "R*", "Audit Log": "R"
        }
    }
}