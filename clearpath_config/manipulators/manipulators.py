# Software License Agreement (BSD)
#
# @author    Luis Camero <lcamero@clearpathrobotics.com>
# @copyright (c) 2024, Clearpath Robotics, Inc., All rights reserved.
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
from typing import List

from clearpath_config.common.types.config import BaseConfig
from clearpath_config.common.types.hostname import Hostname
from clearpath_config.common.types.list import OrderedListConfig
from clearpath_config.common.utils.dictionary import flip_dict
from clearpath_config.manipulators.types.arms import (
    Arm,
    BaseArm,
)
from clearpath_config.manipulators.types.lifts import (
    BaseLift,
    Lift,
)
from clearpath_config.manipulators.types.manipulator import BaseManipulator


class MoveItConfig(BaseConfig):
    ENABLE = 'enable'
    DELAY = 'delay'
    ROS_PARAMETERS = 'ros_parameters'

    TEMPLATE = {
        ENABLE: ENABLE,
        DELAY: DELAY,
        ROS_PARAMETERS: ROS_PARAMETERS
    }

    KEYS = flip_dict(TEMPLATE)

    DEFAULTS = {
        ENABLE: False,
        DELAY: 5.0,
        ROS_PARAMETERS: {}
    }

    def __init__(
            self,
            config: dict = {},
            enable: bool = DEFAULTS[ENABLE],
            delay: float = DEFAULTS[DELAY],
            ros_parameters: dict = DEFAULTS[ROS_PARAMETERS]
            ) -> None:
        self.enable = enable
        self.delay = delay
        self.ros_parameters = ros_parameters
        if config:
            self.from_dict(config)

    @property
    def enable(self) -> bool:
        return self._enable

    @enable.setter
    def enable(self, value: bool) -> None:
        self._enable = bool(value)

    @property
    def delay(self) -> float:
        return self._delay

    @delay.setter
    def delay(self, value: float) -> None:
        if value <= 0:
            raise ValueError(f'MoveIt delay must be greater than 0. Got {value}')
        self._delay = value

    @property
    def ros_parameters(self) -> dict:
        return self._ros_parameters

    @ros_parameters.setter
    def ros_parameters(self, value: dict) -> None:
        if not isinstance(value, dict):
            raise TypeError(f'MoveIt ROS parameters must be a dictionary. Got {value} instead.')
        self._ros_parameters = value

    def from_dict(self, d: dict) -> None:
        if self.ENABLE in d:
            self.enable = d[self.ENABLE]
        if self.DELAY in d:
            self.delay = d[self.DELAY]
        if self.ROS_PARAMETERS in d:
            self.ros_parameters = d[self.ROS_PARAMETERS]

    def to_dict(self) -> dict:
        return {
            self.ENABLE: self.enable,
            self.DELAY: self.delay,
            self.ROS_PARAMETERS: self.ros_parameters
        }


class ManipulatorListConfig(OrderedListConfig[BaseManipulator]):

    def __init__(self) -> None:
        super().__init__(obj_type=BaseManipulator)

    def to_dict(self) -> List[dict]:
        d = []
        for manipulator in self.get_all():
            d.append(manipulator.to_dict())
        return d


class ManipulatorConfig(BaseConfig):
    MOVEIT = 'moveit'
    MANIPULATORS = 'manipulators'
    ARMS = 'arms'
    LIFTS = 'lifts'
    CONTROL_DELAY = 'control_delay'
    # Hostname of the computer that launches the manipulators (empty: every computer)
    LAUNCH_HOSTNAME = 'launch_hostname'
    TEMPLATE = {
        MANIPULATORS: {
            MOVEIT: MOVEIT,
            ARMS: ARMS,
            LIFTS: LIFTS,
            CONTROL_DELAY: CONTROL_DELAY,
            LAUNCH_HOSTNAME: LAUNCH_HOSTNAME,
        }
    }

    KEYS = flip_dict(TEMPLATE)

    DEFAULTS = {
        MOVEIT: MoveItConfig.DEFAULTS,
        ARMS: [],
        LIFTS: [],
        CONTROL_DELAY: 1.0,
        LAUNCH_HOSTNAME: '',
    }

    def __init__(
            self,
            config: dict = {},
            ) -> None:
        # List Initialization
        self._arms = ManipulatorListConfig()
        self._lifts = ManipulatorListConfig()
        self._control_delay = self.DEFAULTS[self.CONTROL_DELAY]
        self._launch_hostname = self.DEFAULTS[self.LAUNCH_HOSTNAME]
        template = {
            self.KEYS[self.MOVEIT]: ManipulatorConfig.moveit,
            self.KEYS[self.ARMS]: ManipulatorConfig.arms,
            self.KEYS[self.LIFTS]: ManipulatorConfig.lifts,
            self.KEYS[self.CONTROL_DELAY]: ManipulatorConfig.control_delay,
            self.KEYS[self.LAUNCH_HOSTNAME]: ManipulatorConfig.launch_hostname,
        }
        super().__init__(template, config, self.MANIPULATORS)

    @property
    def moveit(self) -> MoveItConfig:
        self.set_config_param(
            key=self.KEYS[self.MOVEIT],
            value=self._moveit.to_dict()
        )
        return self._moveit

    @moveit.setter
    def moveit(self, value: dict) -> None:
        if not isinstance(value, dict):
            raise TypeError(f'MoveIt entry under Manipulators must be of type dict. Got {value}')
        self._moveit = MoveItConfig()
        self._moveit.from_dict(value)

    @property
    def arms(self) -> OrderedListConfig:
        self.set_config_param(
            key=self.KEYS[self.ARMS],
            value=self._arms.to_dict()
        )
        return self._arms

    @arms.setter
    def arms(self, value: List[dict]) -> None:
        if not isinstance(value, list):
            raise TypeError(f'Manipulators must be of type "dict". Got {value}')
        for i in value:
            if not isinstance(i, dict):
                raise TypeError(f'Manipulators must be of type "dict". Got {i}')
        arms_list = []
        for d in value:
            arm = Arm(d['model'])
            arm.from_dict(d)
            arms_list.append(arm)
        self._arms.set_all(arms_list)

    @property
    def lifts(self) -> OrderedListConfig:
        self.set_config_param(
            key=self.KEYS[self.LIFTS],
            value=self._lifts.to_dict()
        )
        return self._lifts

    @lifts.setter
    def lifts(self, value: List[dict]) -> None:
        if not isinstance(value, list):
            raise TypeError(f'Lifts must be list of "dict". Got {value}')
        for i in value:
            if not isinstance(i, dict):
                raise TypeError(f'Lifts must me of type "dict". Got {value}')
        lifts_list = []
        for d in value:
            lift = Lift(d['model'])
            lift.from_dict(d)
            lifts_list.append(lift)
        self._lifts.set_all(lifts_list)

    @property
    def control_delay(self) -> float:
        self.set_config_param(
            key=self.KEYS[self.CONTROL_DELAY],
            value=self._control_delay
        )
        return self._control_delay

    @control_delay.setter
    def control_delay(self, value: float) -> None:
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError(
                f'Manipulators control_delay must be a number. Got {value}'
            )
        if value < 0.0:
            raise ValueError(
                f'Manipulators control_delay must be greater than or equal to 0.0. Got {value}'
            )
        self._control_delay = value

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

    def get_all_manipulators(self) -> List[BaseManipulator]:
        manipulators = []
        # Arms
        manipulators.extend(self.get_all_arms())
        manipulators.extend(self.get_all_lifts())
        return manipulators

    def get_all_arms(self) -> List[BaseArm]:
        return self._arms.get_all()

    def get_all_lifts(self) -> List[BaseLift]:
        return self._lifts.get_all()
