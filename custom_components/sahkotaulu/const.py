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
CONF_PRICE_ENTITY = "price_entity"
CONF_PRICE_EXTRA = "price_extra"
DEFAULT_FUSE = 25
DEFAULT_HOUR_LIMIT = 8.0

# Entity ids of a meter that is already in Home Assistant
CONF_POWER = "power"
CONF_POWER_EXPORT = "power_export"
CONF_POWER_PHASES = ("power_l1", "power_l2", "power_l3")
CONF_CURRENT_PHASES = ("current_l1", "current_l2", "current_l3")
CONF_VOLTAGE_PHASES = ("voltage_l1", "voltage_l2", "voltage_l3")
CONF_ENERGY_IMPORT = "energy_import"
CONF_ENERGY_EXPORT = "energy_export"
