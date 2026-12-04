# Software License Agreement (BSD)
#
# @author    Luis Camero <lcamero@clearpathrobotics.com>
# @copyright (c) 2023, Clearpath Robotics, Inc., All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
# * Redistributions of source code must retain the above copyright notice,
#   this list of conditions and the following disclaimer.
# * Redistributions in binary form must reproduce the above copyright notice,
#   this list of conditions and the following disclaimer in the documentation
#   and/or other materials provided with the distribution.
# * Neither the name of Clearpath Robotics nor the names of its contributors
#   may be used to endorse or promote products derived from this software
#   without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
# LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
# CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
# SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
# INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
# CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
# ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.
from clearpath_config.common.types.config import BaseConfig
from clearpath_config.common.types.hostname import Hostname
from clearpath_config.common.types.package_path import PackagePath
from clearpath_config.common.types.platform import (
    IndexingProfile,
    PACSProfile,
)
from clearpath_config.common.utils.dictionary import flip_dict
from clearpath_config.platform.attachments.config import AttachmentsConfig
from clearpath_config.platform.attachments.mux import AttachmentsConfigMux
from clearpath_config.platform.battery import BatteryConfig
from clearpath_config.platform.can import CANAdapterConfig, CANBridgeConfig
from clearpath_config.platform.drivetrain import DrivetrainConfig
from clearpath_config.platform.extras import ExtrasConfig
from clearpath_config.platform.mcu import MCUConfig
from clearpath_config.platform.wireless import WirelessConfig


class DescriptionPackagePath(PackagePath):
    MACRO = 'macro'
    PARAMETERS = 'parameters'

    def __init__(
            self,
            package: str = None,
            path: str = None,
            macro: str = None,
            parameters: dict = None
            ) -> None:
        super().__init__(package, path)
        self.macro = macro
        self.parameters = parameters

    def from_dict(self, config: dict) -> None:
        super().from_dict(config)
        if self.MACRO in config:
            self.macro = config[self.MACRO]
        if self.PARAMETERS in config:
            self.parameters = config[self.PARAMETERS]

    def to_dict(self) -> dict:
        d = super().to_dict()
        d[self.MACRO] = self.macro
        d[self.PARAMETERS] = self.parameters
        return d

    @property
    def macro(self) -> str:
        return self._macro

    @macro.setter
    def macro(self, value: str) -> None:
        self._macro = value

    @property
    def parameters(self) -> dict:
        return self._parameters

    @parameters.setter
    def parameters(self, value: dict) -> None:
        self._parameters = value


class BasePlatformConfig(BaseConfig):

    # --- Platform-specific data (override in concrete subclasses) ---
    NAME = 'generic'
    PACS = PACSProfile(rows=100, columns=100)
    INDEXING = IndexingProfile()
    VALID_BATTERIES = {'unknown': ['unknown']}
    VALID_DRIVETRAIN = {
        'control': ['diff_fwd', 'diff_rwd', 'diff_4wd', 'omni_4wd'],
        'wheels': {
            'front': ['outdoor', 'indoor', 'mecanum', 'tracks', 'caster'],
            'rear': ['outdoor', 'indoor', 'mecanum', 'tracks', 'caster'],
        },
    }
    DEFAULT_CAN_ADAPTERS = []
    DEFAULT_CAN_BRIDGES = []
    _ATTACHMENT_TYPES = {}
    DEFAULT_ATTACHMENTS = []
    DESCRIPTION_PACKAGE = 'clearpath_platform_description'

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        # Each subclass gets its own attachment registry
        cls._ATTACHMENT_TYPES = {}

    @classmethod
    def register_attachment(cls, attachment_cls):
        """Register an attachment type for this platform."""
        type_key = attachment_cls.TYPE
        attachment_cls.ATTACHMENT_MODEL = f'{cls.NAME}.{type_key}'
        cls._ATTACHMENT_TYPES[type_key] = attachment_cls

    @classmethod
    def get_attachment_class(cls, type_key: str):
        """Look up an attachment class by type key."""
        if '.' in type_key:
            prefix, bare_key = type_key.split('.', 1)
            if prefix != cls.NAME:
                # Cross-platform lookup
                from clearpath_config.common.types.platform import Platform
                foreign_cls = Platform.get(prefix)
                return foreign_cls.get_attachment_class(bare_key)
            type_key = bare_key

        if type_key not in cls._ATTACHMENT_TYPES:
            raise KeyError(
                f'{cls.NAME} has no attachment "{type_key}". '
                f'Available: {list(cls._ATTACHMENT_TYPES.keys())}'
            )
        return cls._ATTACHMENT_TYPES[type_key]

    @classmethod
    def is_valid_attachment(cls, type_key: str) -> bool:
        """Return True if type_key resolves to a registered attachment."""
        try:
            cls.get_attachment_class(type_key)
            return True
        except (KeyError, Exception):
            return False

    PLATFORM = 'platform'

    # Controllers
    PS4 = 'ps4'
    PS5 = 'ps5'
    LOGITECH = 'logitech'
    XBOX = 'xbox'
    FORT_VSC = 'fort_vsc'
    CONTROLLERS = [
        PS4,
        PS5,
        LOGITECH,
        XBOX,
        FORT_VSC,
    ]

    CONTROLLER = 'controller'
    ATTACHMENTS = 'attachments'
    CAN_ADAPTERS = 'can_adapters'
    CAN_BRIDGES = 'can_bridges'

    # Extras
    EXTRAS = 'extras'

    # Generic Robot
    DESCRIPTION = 'description'
    LAUNCH = 'launch'
    CONTROL = 'control'

    # Battery
    BATTERY = 'battery'

    # Drivetrain
    DRIVETRAIN = 'drivetrain'

    # MCU
    MCU = 'mcu'

    # Wireless
    WIRELESS = 'wireless'

    # Enable/disable EKF
    ENABLE_EKF = 'enable_ekf'
    # Enable/disable Foxglove bridge
    ENABLE_FOXGLOVE_BRIDGE = 'enable_foxglove_bridge'
    # Enable/disable Wireless Watcher
    ENABLE_WIRELESS_WATCHER = 'enable_wireless_watcher'
    # Hostname of the computer that launches the platform (empty: every computer)
    LAUNCH_HOSTNAME = 'launch_hostname'

    TEMPLATE = {
        PLATFORM: {
            CONTROLLER: CONTROLLER,
            ATTACHMENTS: ATTACHMENTS,
            CAN_ADAPTERS: CAN_ADAPTERS,
            CAN_BRIDGES: CAN_BRIDGES,
            EXTRAS: EXTRAS,
            DESCRIPTION: DESCRIPTION,
            LAUNCH: LAUNCH,
            CONTROL: CONTROL,
            BATTERY: BATTERY,
            DRIVETRAIN: DRIVETRAIN,
            MCU: MCU,
            WIRELESS: WIRELESS,
            ENABLE_EKF: ENABLE_EKF,
            ENABLE_FOXGLOVE_BRIDGE: ENABLE_FOXGLOVE_BRIDGE,
            ENABLE_WIRELESS_WATCHER: ENABLE_WIRELESS_WATCHER,
            LAUNCH_HOSTNAME: LAUNCH_HOSTNAME,
        }
    }

    KEYS = flip_dict(TEMPLATE)

    DEFAULTS = {
        # PLATFORM
        CONTROLLER: PS4,
        ATTACHMENTS: {},
        CAN_ADAPTERS: {},
        CAN_BRIDGES: {},
        EXTRAS: ExtrasConfig.DEFAULTS,
        DESCRIPTION: '',
        LAUNCH: '',
        CONTROL: '',
        BATTERY: BatteryConfig.DEFAULTS,
        DRIVETRAIN: DrivetrainConfig.DEFAULTS,
        MCU: MCUConfig.DEFAULTS,
        WIRELESS: WirelessConfig.DEFAULTS,
        ENABLE_EKF: True,
        ENABLE_FOXGLOVE_BRIDGE: True,
        ENABLE_WIRELESS_WATCHER: None,
        LAUNCH_HOSTNAME: '',
    }

    def __init__(
            self,
            config: dict = {},
            controller: str = DEFAULTS[CONTROLLER],
            attachments: dict = DEFAULTS[ATTACHMENTS],
            can_adapters: dict = DEFAULTS[CAN_ADAPTERS],
            can_bridges: dict = DEFAULTS[CAN_BRIDGES],
            battery: dict = DEFAULTS[BATTERY],
            extras: dict = DEFAULTS[EXTRAS],
            drivetrain: dict = DEFAULTS[DRIVETRAIN],
            mcu: dict = DEFAULTS[MCU],
            wireless: dict = DEFAULTS[WIRELESS],
            enable_ekf: bool = DEFAULTS[ENABLE_EKF],
            enable_foxglove_bridge: bool = DEFAULTS[ENABLE_FOXGLOVE_BRIDGE],
            enable_wireless_watcher: bool = DEFAULTS[ENABLE_WIRELESS_WATCHER],
            launch_hostname: str = DEFAULTS[LAUNCH_HOSTNAME],
            ) -> None:
        # Initialization
        self._config = {}
        self.controller = controller
        self.attachments = attachments
        self.can_adapters = can_adapters
        self.can_bridges = can_bridges
        self._battery = BatteryConfig(battery)
        self._extras = ExtrasConfig(extras)
        self.description = self.DEFAULTS[self.DESCRIPTION]
        self.launch = self.DEFAULTS[self.LAUNCH]
        self.control = self.DEFAULTS[self.CONTROL]
        self._drivetrain = DrivetrainConfig(drivetrain)
        self._mcu = MCUConfig(mcu)
        self._wireless = WirelessConfig(wireless)
        self.enable_ekf = enable_ekf
        self.enable_foxglove_bridge = enable_foxglove_bridge
        self.launch_hostname = launch_hostname

        # Deprecated; this has moved to wireless.enable_wireless_watcher
        # only set it if the user has the legacy field
        if enable_wireless_watcher is not None:
            self.enable_wireless_watcher = enable_wireless_watcher

        # Setter Template
        setters = {
            self.KEYS[self.CONTROLLER]: BasePlatformConfig.controller,
            self.KEYS[self.ATTACHMENTS]: BasePlatformConfig.attachments,
            self.KEYS[self.CAN_ADAPTERS]: BasePlatformConfig.can_adapters,
            self.KEYS[self.CAN_BRIDGES]: BasePlatformConfig.can_bridges,
            self.KEYS[self.BATTERY]: BasePlatformConfig.battery,
            self.KEYS[self.EXTRAS]: BasePlatformConfig.extras,
            self.KEYS[self.DRIVETRAIN]: BasePlatformConfig.drivetrain,
            self.KEYS[self.MCU]: BasePlatformConfig.mcu,
            self.KEYS[self.WIRELESS]: BasePlatformConfig.wireless,
            self.KEYS[self.ENABLE_EKF]: BasePlatformConfig.enable_ekf,
            self.KEYS[self.ENABLE_FOXGLOVE_BRIDGE]: BasePlatformConfig.enable_foxglove_bridge,
            self.KEYS[self.ENABLE_WIRELESS_WATCHER]: BasePlatformConfig.enable_wireless_watcher,
            self.KEYS[self.LAUNCH_HOSTNAME]: BasePlatformConfig.launch_hostname,
        }
        super().__init__(setters, config, self.PLATFORM)

    def update(self, serial_number=False) -> None:
        if serial_number:
            # Reload attachments
            self.attachments = None
            # TODO: Set PACS Profile
            # Reload extras
            self.extras.update(serial_number=serial_number)
            # Generic Robot Launch and URDF
            if BaseConfig.get_platform_model() == 'generic':
                # Add to Template
                template = self.template
                if self.KEYS[self.DESCRIPTION] not in template:
                    template[self.KEYS[self.DESCRIPTION]] = BasePlatformConfig.description
                if self.KEYS[self.LAUNCH] not in template:
                    template[self.KEYS[self.LAUNCH]] = BasePlatformConfig.launch
                if self.KEYS[self.CONTROL] not in template:
                    template[self.KEYS[self.CONTROL]] = BasePlatformConfig.control
                self.template = template
            else:
                template = self.template
                if self.KEYS[self.DESCRIPTION] in template:
                    del template[self.KEYS[self.DESCRIPTION]]
                if self.KEYS[self.LAUNCH] in template:
                    del template[self.KEYS[self.LAUNCH]]
                if self.KEYS[self.CONTROL] in template:
                    del template[self.KEYS[self.CONTROL]]
                self.template = template
            # Reload battery
            self.battery.update(serial_number=serial_number)
            self.can_adapters.update(serial_number=serial_number)
            self.can_bridges.update(serial_number=serial_number)
            self.drivetrain.update(serial_number=serial_number)

    @property
    def controller(self) -> str:
        self.set_config_param(
            key=self.KEYS[self.CONTROLLER],
            value=self._controller
        )
        return self._controller

    @controller.setter
    def controller(self, value: str) -> None:
        if value.lower() not in self.CONTROLLERS:
            raise ValueError(f'"{value.lower()}" controller is invalid. Must be one of "{self.CONTROLLERS}"')  # noqa:501
        self._controller = value.lower()

    @property
    def attachments(self) -> AttachmentsConfig:
        self.set_config_param(
            key=self.KEYS[self.ATTACHMENTS],
            value=self._attachments.config
        )
        return self._attachments

    @attachments.setter
    def attachments(self, value: dict) -> None:
        self._attachments = AttachmentsConfigMux(
            self.get_platform_model(), value)

    @property
    def can_adapters(self) -> CANAdapterConfig:
        self.set_config_param(
            key=self.KEYS[self.CAN_ADAPTERS],
            value=self._can_adapters.config
        )
        return self._can_adapters

    @can_adapters.setter
    def can_adapters(self, value: dict) -> None:
        self._can_adapters = CANAdapterConfig()
        self._can_adapters.update(True)
        self._can_adapters.config = value

    @property
    def can_bridges(self) -> CANBridgeConfig:
        self.set_config_param(
            key=self.KEYS[self.CAN_BRIDGES],
            value=self._can_bridges.config
        )
        return self._can_bridges

    @can_bridges.setter
    def can_bridges(self, value: dict) -> None:
        self._can_bridges = CANBridgeConfig()
        self._can_bridges.update(True)
        self._can_bridges.config = value

    @property
    def extras(self) -> ExtrasConfig:
        self.set_config_param(
            key=self.KEYS[self.EXTRAS],
            value=self._extras.config[self.EXTRAS]
        )
        return self._extras

    @extras.setter
    def extras(self, value: dict | ExtrasConfig) -> None:
        if isinstance(value, dict):
            self._extras.config = value
        elif isinstance(value, ExtrasConfig):
            self._extras = value
        else:
            if not (isinstance(value, dict) or isinstance(value, ExtrasConfig)):
                raise TypeError(f'Extras {value} must be of type "dict" or "ExtrasConfig"')

    def get_controller(self) -> str:
        return self.controller

    @property
    def description(self) -> dict:
        if self.KEYS[self.DESCRIPTION] not in self.template:
            return self._description.to_dict()
        self.set_config_param(
            key=self.KEYS[self.DESCRIPTION],
            value=self._description.to_dict()
        )
        return self._description.to_dict()

    @description.setter
    def description(self, value: dict) -> None:
        self._description = DescriptionPackagePath()
        self._description.from_dict(value)

    @property
    def launch(self) -> dict:
        if self.KEYS[self.LAUNCH] not in self.template:
            return self._launch.to_dict()
        self.set_config_param(
            key=self.KEYS[self.LAUNCH],
            value=self._launch.to_dict()
        )
        return self._launch.to_dict()

    @launch.setter
    def launch(self, value: dict) -> None:
        self._launch = PackagePath()
        self._launch.from_dict(value)

    @property
    def control(self) -> dict:
        if self.KEYS[self.CONTROL] not in self.template:
            return self._control.to_dict()
        self.set_config_param(
            key=self.KEYS[self.CONTROL],
            value=self._control.to_dict(),
        )
        return self._control.to_dict()

    @control.setter
    def control(self, value: dict) -> None:
        self._control = PackagePath()
        self._control.from_dict(value)

    @property
    def battery(self) -> BatteryConfig:
        self.set_config_param(
            key=self.KEYS[self.BATTERY],
            value=self._battery.config[self.BATTERY]
        )
        return self._battery

    @battery.setter
    def battery(self, value: dict | BatteryConfig) -> None:
        if isinstance(value, dict):
            self._battery.config = value
        elif isinstance(value, BatteryConfig):
            self._battery = value
        else:
            if not (isinstance(value, dict) or isinstance(value, BatteryConfig)):
                raise TypeError(f'Battery configuration {value} must be of type "dict" or "BatteryConfig"')  # noqa:E501

    @property
    def drivetrain(self) -> DrivetrainConfig:
        self.set_config_param(
            key=self.KEYS[self.DRIVETRAIN],
            value=self._drivetrain.config[self.DRIVETRAIN]
        )
        return self._drivetrain

    @drivetrain.setter
    def drivetrain(self, value: dict | DrivetrainConfig) -> None:
        if isinstance(value, dict):
            self._drivetrain.config = value
        elif isinstance(value, DrivetrainConfig):
            self._drivetrain = value
        else:
            if not (isinstance(value, dict) or isinstance(value, DrivetrainConfig)):
                raise TypeError(f'Drivetrain configuration {value} must be of type "dict" or "DrivetrainConfig"')  # noqa:E501

    @property
    def mcu(self) -> MCUConfig:
        self.set_config_param(
            key=self.KEYS[self.MCU],
            value=self._mcu.config[self.MCU]
        )
        return self._mcu

    @mcu.setter
    def mcu(self, value: dict | MCUConfig) -> None:
        if isinstance(value, dict):
            self._mcu.config = value
        elif isinstance(value, MCUConfig):
            self._mcu = value
        else:
            if not (isinstance(value, dict) or isinstance(value, MCUConfig)):
                raise TypeError(f'MCU protocol configuration {value} must be of type "dict" or "MCUConfig"')  # noqa:E501

    @property
    def wireless(self) -> WirelessConfig:
        return self._wireless

    @wireless.setter
    def wireless(self, value: dict | WirelessConfig) -> None:
        if isinstance(value, dict):
            self._wireless.config = value
        elif isinstance(value, WirelessConfig):
            self._wireless = value
        else:
            raise TypeError(f'Wireless configuration must be of type "dict" or "WirelessConfig". Got {value}')  # noqa: E501

    @property
    def enable_ekf(self) -> bool:
        self.set_config_param(
            key=self.KEYS[self.ENABLE_EKF],
            value=self._enable_ekf
        )
        return self._enable_ekf

    @enable_ekf.setter
    def enable_ekf(self, value: bool) -> None:
        self._enable_ekf = value

    @property
    def enable_foxglove_bridge(self) -> bool:
        self.set_config_param(
            key=self.KEYS[self.ENABLE_FOXGLOVE_BRIDGE],
            value=self._enable_foxglove_bridge
        )
        return self._enable_foxglove_bridge

    @enable_foxglove_bridge.setter
    def enable_foxglove_bridge(self, value: bool) -> None:
        self._enable_foxglove_bridge = value

    @property
    def launch_hostname(self) -> str:
        self.set_config_param(
            key=self.KEYS[self.LAUNCH_HOSTNAME],
            value=self._launch_hostname
        )
        return self._launch_hostname

    @launch_hostname.setter
    def launch_hostname(self, value: str | None) -> None:
        self._launch_hostname = Hostname.optional(value)

    @property
    def enable_wireless_watcher(self) -> bool:
        return self.wireless.enable_wireless_watcher

    @enable_wireless_watcher.setter
    def enable_wireless_watcher(self, value: bool) -> None:
        if value is not None:
            print('Deprecation notice: platform.enable_wireless_watcher has moved to platform.wireless.enable_wireless_watcher (b)')  # noqa: E501
            self.wireless.enable_wireless_watcher = value
