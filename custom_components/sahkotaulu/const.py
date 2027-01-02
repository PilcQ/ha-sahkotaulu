"""Constants of the Sähkötaulu integration."""

from __future__ import annotations

DOMAIN = "sahkotaulu"

CONF_SOURCE = "source"
SOURCE_COZIFY = "cozify_han"
SOURCE_ENTITIES = "entities"

CONF_ROLE = "role"
ROLE_MAIN = "main"
ROLE_PRODUCTION = "production"
ROLE_CONSUMPTION = "consumption"
ROLES = [ROLE_MAIN, ROLE_PRODUCTION, ROLE_CONSUMPTION]

CONF_FUSE = "main_fuse"
CONF_HOUR_LIMIT = "hour_limit"
DEFAULT_FUSE = 25
DEFAULT_HOUR_LIMIT = 8.0
CONF_SMALLEST_NEW = "smallest_new"
DEFAULT_SMALLEST_NEW = 500  # watts. A smaller unknown load is seldom recognised well

# Where the price of electricity comes from
CONF_PRICE_SOURCE = "price_source"
PRICE_NONE = "none"
PRICE_READER = "cozify"
PRICE_FIXED = "fixed"
PRICE_SENSOR = "sensor"
PRICE_SPOT = "spot"
CONF_SPOT_FIRST = "spot_first"
CONF_SPOT_BACKUP = "spot_backup"
SPOT_READER = "cozify"
SPOT_PORSSISAHKO = "porssisahko"
SPOT_HINTA = "spot_hinta"
CONF_PRICE_FIXED = "price_fixed"
CONF_FIXED_MARGIN = "price_fixed_margin"
CONF_FIXED_OTHER = "price_fixed_other"
CONF_FIXED_NEXT = "price_fixed_next"  # the next energy price and the day it begins
CONF_FIXED_FROM = "price_fixed_from"
CONF_PRICE_ENTITY = "price_entity"
CONF_NEXT = "next_contract"  # a contract of electricity that begins later: "at" and its "options", see coming.py
CONF_PRICE_EXTRA = "price_extra"
CONF_SELLER = "price_seller"
CONF_SELLER_MONTH = "price_month"
CONF_CONTRACT_REMIND = "contract_remind"  # days before the end of the contract when the reminder comes
CONF_CONTRACT_END = "contract_end"  # the last day of the electricity contract, as a date

# Companies that sell electricity to homes in Finland, from the open data of eSett and price comparisons, December 2026.
# Any other name can be typed.
FINNISH_SELLERS = [
    "Aalto Energia",
    "Alajärven Sähkö",
    "Cheap Energy Finland",
    "Esse Elektro-Kraft",
    "Fortum",
    "Greenely",
    "Hehku Energia",
    "Helen",
    "Herrfors",
    "Iin Energia",
    "Imatran Seudun Sähkö",
    "Jylhän Sähköosuuskunta",
    "Keravan Energia",
    "Keuruun Sähkö",
    "Koillis-Satakunnan Sähkö",
    "Kokkolan Energia",
    "Korpelan Energia",
    "Kronoby Elverk",
    "Kuoreveden Sähkö",
    "Köyliön-Säkylän Sähkö",
    "Lammaisten Energia",
    "Lankosken Sähkö",
    "Lehtimäen Sähkö",
    "Lännen Omavoima",
    "Nordic Green Energy",
    "Nurmijärven Sähkö",
    "Nykarleby Kraftverk",
    "Oomi",
    "Paneliankosken Voima",
    "Parikkalan Valo",
    "Pohjois-Karjalan Sähkö",
    "Porvoon Energia",
    "Raaseporin Energia",
    "Sallila Energia",
    "Seinäjoen Energia",
    "Turku Energia",
    "Vaasan Sähkö",
    "Vattenfall",
    "Vetelin Energia",
    "Vihreä Älyenergia",
    "Vimpelin Voima",
    "Äänekosken Energia",
]

# What the network company charges on top of it
CONF_TRANSFER = "transfer_type"
TRANSFER_NONE = "none"
TRANSFER_GENERAL = "general"
TRANSFER_NIGHT = "night"
TRANSFER_SEASON = "season"
TRANSFERS = [TRANSFER_GENERAL, TRANSFER_NIGHT, TRANSFER_SEASON]
CONF_TRANSFER_PRICE = "transfer_price"
CONF_TRANSFER_LOW = "transfer_price_low"
CONF_TRANSFER_MONTH = "transfer_month"
CONF_TAX = "electricity_tax"
CONF_COMPANY = "transfer_company"
CONF_TRANSFER_LISTED = "transfer_listed"  # follow the price list of the company in transfer_prices.json
CONF_TRANSFER_CHECKED = "transfer_checked"  # the day when the user last saved typed prices
CONF_TRANSFER_SEEN = "transfer_seen"  # what the price list told when the typed prices were saved
CONF_TRANSFER_UPDATES = "transfer_updates"  # fetch the price lists once a day, see price_list.py
CONF_FAULT_PHONE = "fault_phone"  # typed by the user. None or missing: that of the company in fault_services.py
CONF_POWER_FEE = "power_fee_enabled"  # the contract of transfer has a power fee
CONF_POWER_PRICE = "power_fee_price"  # euros for a kilowatt in a month
CONF_POWER_THRESHOLD = "power_fee_threshold"  # None: 8 kW, or nothing above 63 A
CONF_POWER_RULE = "power_fee_rule"
CONF_POWER_NIGHT = "power_fee_night"  # how many percent of the power at night is billed
CONF_SHADOW = "shadow_calculation_enabled"  # the coming power fee is only worked out
CONF_SHADOW_PRICE = "shadow_price"
DEFAULT_SHADOW_PRICE = 2.0  # an assumption, because no company has told its price yet
NATIONAL_THRESHOLD = 8.0  # kilowatts without a fee in the national model, up to 63 A
CONF_COMPARISON = "comparison"  # another transfer product of the same company, see contracts.py
CONF_HISTORY = "contract_history"  # earlier contracts of electricity and transfer, see contracts.py

# Finnish network companies, from the list by the ELY Centres of their areas. Any other name can be typed.
FINNISH_COMPANIES = [
    "Alajärven Sähkö Oy",
    "Alva Sähköverkko Oy",
    "Caruna Espoo Oy",
    "Caruna Oy",
    "Elenia Verkko Oyj",
    "Enontekiön Sähkö Oy",
    "ESE-Verkko Oy",
    "Esse Elektro-Kraft Ab",
    "Forssan Verkkopalvelut Oy",
    "Haminan Energia Oy",
    "Haukiputaan Sähköosuuskunta",
    "Helen Sähköverkko Oy",
    "Herrfors Nät-Verkko Oy Ab",
    "Iin Energia Oy",
    "Imatran Seudun Sähkönsiirto Oy",
    "Jeppo Kraft Andelslag",
    "Jylhän Sähköosuuskunta",
    "Järvi-Suomen Energia Oy",
    "Kajave Oy",
    "Kemin Energia ja Vesi Oy",
    "Keminmaan Energia ja Vesi Oy",
    "Keravan Energia Oy",
    "Keuruun Sähkö Oy",
    "Koillis-Lapin Sähkö Oy",
    "Koillis-Satakunnan Sähkö Oy",
    "Kokemäen Sähkö Oy",
    "Kokkolan Energiaverkot Oy",
    "Kronoby Elverk Ab",
    "KSS Verkko Oy",
    "Kuopion Sähköverkko Oy",
    "Kuoreveden Sähkö Oy",
    "Kymenlaakson Sähköverkko Oy",
    "Köyliön-Säkylän Sähkö Oy",
    "Lahti Energia Sähköverkko Oy",
    "Lammaisten Energia Oy",
    "Lankosken Sähkö Oy",
    "Lappeenrannan Energiaverkot Oy",
    "Lehtimäen Sähkö Oy",
    "Leppäkosken Sähkö Oy",
    "Mariehamns Energi Ab",
    "Muonion Sähköosuuskunta",
    "Naantalin Energia Oy",
    "Nivos Verkot Oy",
    "Nurmijärven Sähköverkko Oy",
    "Nykarleby Kraftverk Ab",
    "Okun Energia Oy",
    "Oulun Energia Sähköverkko Oy",
    "Oulun Seudun Sähkö Verkkopalvelut Oy",
    "Paneliankosken Voima Oy",
    "Parikkalan Valo Oy",
    "PKS Sähkönsiirto Oy",
    "Pori Energia Sähköverkot Oy",
    "Porvoon Sähköverkko Oy",
    "Raahen Energia Oy",
    "Rantakairan Sähkö Oy",
    "Raseborgs Energi Ab",
    "Rauman Energia Sähköverkko Oy",
    "Rovakaira Oy",
    "Rovaniemen Verkko Oy",
    "Sallila Sähkönsiirto Oy",
    "Savon Voima Verkko Oy",
    "Seiverkot Oy",
    "Sipoon Energia Oy",
    "Tampereen Energia Sähköverkko Oy",
    "Tenergia Oy",
    "TLS Verkko Oy",
    "Tornion Energia Oy",
    "Tunturiverkko Oy",
    "Turku Energia Sähköverkot Oy",
    "Vaasan Sähköverkko Oy",
    "Vakka-Suomen Voima Oy",
    "Valkeakosken Energia Oy",
    "Vantaan Energia Sähköverkot Oy",
    "Vatajankoski Sähköverkko Oy",
    "Verkko Korpela Oy",
    "Vetelin Energia Oy",
    "Vimpelin Voima Oy",
    "Ålands Elandelslag",
    "Äänekosken Energia Oy",
]

# What the user tells about the house. The weather card names its numbers by these
CONF_HEATING = "heating"
CONF_EXTRA_HEAT = "extra_heat"
CONF_FLOOR_AREA = "floor_area"  # square metres that are heated. None or missing: not told
CONF_WATER = "water"  # how the tap water is heated, see WATERS
CONF_ZONE = "climate_zone"  # of the four of Finland, for the coldest design temperature
CONF_RENOVATION = "renovation"  # the day of a renovation, to compare the use before and after
HEATINGS = ["direct", "storage", "air_water", "ground_source", "district", "other"]
EXTRA_HEATS = ["none", "air_pump", "wood"]
WATERS = ["heating", "electric", "other"]
CLIMATE_ZONES = ["1", "2", "3", "4"]

# Entity ids of a meter that is already in Home Assistant
CONF_POWER = "power"
CONF_POWER_EXPORT = "power_export"
CONF_POWER_PHASES = ("power_l1", "power_l2", "power_l3")
CONF_CURRENT_PHASES = ("current_l1", "current_l2", "current_l3")
CONF_VOLTAGE_PHASES = ("voltage_l1", "voltage_l2", "voltage_l3")
CONF_ENERGY_IMPORT = "energy_import"
CONF_ENERGY_EXPORT = "energy_export"
