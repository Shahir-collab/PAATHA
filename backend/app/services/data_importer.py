from typing import List, Dict, Tuple
from app.models.enums import BusTypeEnum

class KSRTCDataImporter:
    """Imports and normalizes KSRTC schedule data into the database."""
    
    ABBREVIATION_MAP = {
        'KTR': 'Kottarakkara', 'KTM': 'Kottayam', 'PLKD': 'Palakkad',
        'ALP': 'Alappuzha', 'EKM': 'Ernakulam', 'ERKM': 'Ernakulam',
        'TSR': 'Thrissur', 'ANK': 'Angamaly', 'KLM': 'Kollam',
        'TVM': 'Thiruvananthapuram', 'KKD': 'Kozhikode', 'KKLM': 'Kozhikkalam',
        'PNK': 'Ponkunnam', 'ATL': 'Attingal', 'SRR': 'Shoranur',
        'WLYR': 'Walayar', 'KNR': 'Kannur',
        'MLM': 'Malappuram', 'ALPY': 'Alappuzha', 'PKDI': 'Palakkad',
        'MVP': 'Mavelikkara', 'PTA': 'Pathanamthitta', 'IDK': 'Idukki',
        'WYD': 'Wayanad', 'KSD': 'Kasaragod', 'KSGD': 'Kasaragod'
    }
    
    BUS_TYPE_MAP = {
        'SUPER FAST': BusTypeEnum.SUPER_FAST,
        'SUPERFAST': BusTypeEnum.SUPER_FAST,
        'SUPER EXPRESS': BusTypeEnum.SUPER_EXPRESS,
        'FAST': BusTypeEnum.FAST,
        'FAST PASSENGER': BusTypeEnum.FAST,
        'LS FAST': BusTypeEnum.FAST,
        'ORDINARY': BusTypeEnum.ORDINARY,
        'SWIFT': BusTypeEnum.SWIFT,
        'AC': BusTypeEnum.AC,
        'LF A/C': BusTypeEnum.LOW_FLOOR_AC,
        'LOW FLOOR AC': BusTypeEnum.LOW_FLOOR_AC,
        'GARUDA': BusTypeEnum.GARUDA,
        'TOWN TO TOWN': BusTypeEnum.TOWN_TO_TOWN,
    }

    async def import_services(self, data: List[Dict], db_session) -> Dict:
        imported = 0
        skipped = 0
        errors = []

        for record in data:
            try:
                enum_type, orig = self.normalize_bus_type(record.get('bus_type', 'ORDINARY'))
                vias = self.resolve_via(record.get('via', ''))
                # DB logic here
                imported += 1
            except Exception as e:
                errors.append(str(e))
                skipped += 1

        return {'imported': imported, 'skipped': skipped, 'errors': errors}

    def resolve_via(self, via_text: str) -> List[str]:
        if not via_text:
            return []
        parts = [p.strip() for p in via_text.split('-')]
        return [self.ABBREVIATION_MAP.get(p.upper(), p) for p in parts]

    def normalize_bus_type(self, raw: str) -> Tuple[BusTypeEnum, str]:
        enum_val = self.BUS_TYPE_MAP.get(raw.upper(), BusTypeEnum.ORDINARY)
        return enum_val, raw
