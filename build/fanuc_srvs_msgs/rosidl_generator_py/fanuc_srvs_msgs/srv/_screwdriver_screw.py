# generated from rosidl_generator_py/resource/_idl.py.em
# with input from fanuc_srvs_msgs:srv/ScrewdriverScrew.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_ScrewdriverScrew_Request(type):
    """Metaclass of message 'ScrewdriverScrew_Request'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
    }

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('fanuc_srvs_msgs')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'fanuc_srvs_msgs.srv.ScrewdriverScrew_Request')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__screwdriver_screw__request
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__screwdriver_screw__request
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__screwdriver_screw__request
            cls._TYPE_SUPPORT = module.type_support_msg__srv__screwdriver_screw__request
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__screwdriver_screw__request

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class ScrewdriverScrew_Request(metaclass=Metaclass_ScrewdriverScrew_Request):
    """Message class 'ScrewdriverScrew_Request'."""

    __slots__ = [
        '_force',
        '_screw_length',
        '_wait',
    ]

    _fields_and_field_types = {
        'force': 'int64',
        'screw_length': 'int64',
        'wait': 'int64',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('int64'),  # noqa: E501
        rosidl_parser.definition.BasicType('int64'),  # noqa: E501
        rosidl_parser.definition.BasicType('int64'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.force = kwargs.get('force', int())
        self.screw_length = kwargs.get('screw_length', int())
        self.wait = kwargs.get('wait', int())

    def __repr__(self):
        typename = self.__class__.__module__.split('.')
        typename.pop()
        typename.append(self.__class__.__name__)
        args = []
        for s, t in zip(self.__slots__, self.SLOT_TYPES):
            field = getattr(self, s)
            fieldstr = repr(field)
            # We use Python array type for fields that can be directly stored
            # in them, and "normal" sequences for everything else.  If it is
            # a type that we store in an array, strip off the 'array' portion.
            if (
                isinstance(t, rosidl_parser.definition.AbstractSequence) and
                isinstance(t.value_type, rosidl_parser.definition.BasicType) and
                t.value_type.typename in ['float', 'double', 'int8', 'uint8', 'int16', 'uint16', 'int32', 'uint32', 'int64', 'uint64']
            ):
                if len(field) == 0:
                    fieldstr = '[]'
                else:
                    assert fieldstr.startswith('array(')
                    prefix = "array('X', "
                    suffix = ')'
                    fieldstr = fieldstr[len(prefix):-len(suffix)]
            args.append(s[1:] + '=' + fieldstr)
        return '%s(%s)' % ('.'.join(typename), ', '.join(args))

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        if self.force != other.force:
            return False
        if self.screw_length != other.screw_length:
            return False
        if self.wait != other.wait:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def force(self):
        """Message field 'force'."""
        return self._force

    @force.setter
    def force(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'force' field must be of type 'int'"
            assert value >= -9223372036854775808 and value < 9223372036854775808, \
                "The 'force' field must be an integer in [-9223372036854775808, 9223372036854775807]"
        self._force = value

    @builtins.property
    def screw_length(self):
        """Message field 'screw_length'."""
        return self._screw_length

    @screw_length.setter
    def screw_length(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'screw_length' field must be of type 'int'"
            assert value >= -9223372036854775808 and value < 9223372036854775808, \
                "The 'screw_length' field must be an integer in [-9223372036854775808, 9223372036854775807]"
        self._screw_length = value

    @builtins.property
    def wait(self):
        """Message field 'wait'."""
        return self._wait

    @wait.setter
    def wait(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'wait' field must be of type 'int'"
            assert value >= -9223372036854775808 and value < 9223372036854775808, \
                "The 'wait' field must be an integer in [-9223372036854775808, 9223372036854775807]"
        self._wait = value


# Import statements for member types

# already imported above
# import builtins

# already imported above
# import rosidl_parser.definition


class Metaclass_ScrewdriverScrew_Response(type):
    """Metaclass of message 'ScrewdriverScrew_Response'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
    }

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('fanuc_srvs_msgs')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'fanuc_srvs_msgs.srv.ScrewdriverScrew_Response')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__screwdriver_screw__response
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__screwdriver_screw__response
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__screwdriver_screw__response
            cls._TYPE_SUPPORT = module.type_support_msg__srv__screwdriver_screw__response
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__screwdriver_screw__response

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class ScrewdriverScrew_Response(metaclass=Metaclass_ScrewdriverScrew_Response):
    """Message class 'ScrewdriverScrew_Response'."""

    __slots__ = [
        '_success',
    ]

    _fields_and_field_types = {
        'success': 'boolean',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        self.success = kwargs.get('success', bool())

    def __repr__(self):
        typename = self.__class__.__module__.split('.')
        typename.pop()
        typename.append(self.__class__.__name__)
        args = []
        for s, t in zip(self.__slots__, self.SLOT_TYPES):
            field = getattr(self, s)
            fieldstr = repr(field)
            # We use Python array type for fields that can be directly stored
            # in them, and "normal" sequences for everything else.  If it is
            # a type that we store in an array, strip off the 'array' portion.
            if (
                isinstance(t, rosidl_parser.definition.AbstractSequence) and
                isinstance(t.value_type, rosidl_parser.definition.BasicType) and
                t.value_type.typename in ['float', 'double', 'int8', 'uint8', 'int16', 'uint16', 'int32', 'uint32', 'int64', 'uint64']
            ):
                if len(field) == 0:
                    fieldstr = '[]'
                else:
                    assert fieldstr.startswith('array(')
                    prefix = "array('X', "
                    suffix = ')'
                    fieldstr = fieldstr[len(prefix):-len(suffix)]
            args.append(s[1:] + '=' + fieldstr)
        return '%s(%s)' % ('.'.join(typename), ', '.join(args))

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        if self.success != other.success:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def success(self):
        """Message field 'success'."""
        return self._success

    @success.setter
    def success(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'success' field must be of type 'bool'"
        self._success = value


class Metaclass_ScrewdriverScrew(type):
    """Metaclass of service 'ScrewdriverScrew'."""

    _TYPE_SUPPORT = None

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('fanuc_srvs_msgs')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'fanuc_srvs_msgs.srv.ScrewdriverScrew')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._TYPE_SUPPORT = module.type_support_srv__srv__screwdriver_screw

            from fanuc_srvs_msgs.srv import _screwdriver_screw
            if _screwdriver_screw.Metaclass_ScrewdriverScrew_Request._TYPE_SUPPORT is None:
                _screwdriver_screw.Metaclass_ScrewdriverScrew_Request.__import_type_support__()
            if _screwdriver_screw.Metaclass_ScrewdriverScrew_Response._TYPE_SUPPORT is None:
                _screwdriver_screw.Metaclass_ScrewdriverScrew_Response.__import_type_support__()


class ScrewdriverScrew(metaclass=Metaclass_ScrewdriverScrew):
    from fanuc_srvs_msgs.srv._screwdriver_screw import ScrewdriverScrew_Request as Request
    from fanuc_srvs_msgs.srv._screwdriver_screw import ScrewdriverScrew_Response as Response

    def __init__(self):
        raise NotImplementedError('Service classes can not be instantiated')
