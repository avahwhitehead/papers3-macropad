import os, sys, io
import M5
from M5 import *
import asyncio
from usb.device.keyboard import Keyboard
from usb.device.hid import KeyCode
from utility import print_error_msg

import math
import network

import avahw_display

# For keycodes, see: https://github.com/micropython/micropython-lib/blob/master/micropython/usb/usb-device-keyboard/usb/device/keyboard.py

print("Running version:", sys.version)

def get_layers():
    return [
        {
            'name': 'Home',
            'rows': 3,
            'columns': 2,
            'commands': [
                {
                    'icon': 'Hi',
                    'macro': 'Hello, World!',
                },
                {
                    'icon': 'Task Manager',
                    'macro': [
                        {
                            'text': [KeyCode.ESCAPE],
                            'left_ctrl': True,
                            'left_shift': True,
                        },
                    ]
                },
                {
                    'icon': 'Terminal',
                    'macro': [
                        {
                            'text': KeyCode.T,
                            'left_alt': True,
                            'left_ctrl': True,
                        },
                    ],
                },
                {
                    'icon': 'RDP Terminal',
                    'macro': [
                        {
                            'text': KeyCode.T,
                            'left_alt': True,
                            'left_ctrl': True,
                            'left_shift': True,
                        },
                    ],
                },
            ]
        },
        {
            'name': 'Office',
            'rows': 3,
            'columns': 2,
            'commands': [
                {
                    'icon': 'Delete Line',
                    'macro': [
                        {
                            'text': KeyCode.DELETE,
                            'left_shift': True,
                        },
                    ]
                },
                {
                    'icon': 'Exit telnet',
                    'macro': [
                        {
                            'text': ']',
                            'left_ctrl': True,
                        },
                        {
                            'text': 'quit',
                        },
                        {
                            'text': KeyCode.ENTER,
                        },
                    ]
                },
                {
                    'icon': 'Terminal',
                    'macro': [
                        {
                            'text': KeyCode.T,
                            'left_alt': True,
                            'left_ctrl': True,
                            'left_shift': True,
                        },
                    ],
                },
                {
                    'icon': 'Everything',
                    'macro': [
                        {
                            'text': KeyCode.E,
                            'left_alt': True,
                            'left_ctrl': True,
                            'left_shift': True,
                        },
                    ],
                },
            ]
        },
        {
            'name': 'Numpad',
            'rows': 4,
            'columns': 3,
            'commands': [
                {
                    'icon': '7',
                    'macro': [
                        {
                            'text': KeyCode.KP_7,
                        },
                    ]
                },
                {
                    'icon': '8',
                    'macro': [
                        {
                            'text': KeyCode.KP_8,
                        },
                    ]
                },
                {
                    'icon': '9',
                    'macro': [
                        {
                            'text': KeyCode.KP_9,
                        },
                    ]
                },
                {
                    'icon': '4',
                    'macro': [
                        {
                            'text': KeyCode.KP_4,
                        },
                    ]
                },
                {
                    'icon': '5',
                    'macro': [
                        {
                            'text': KeyCode.KP_5,
                        },
                    ]
                },
                {
                    'icon': '6',
                    'macro': [
                        {
                            'text': KeyCode.KP_6,
                        },
                    ]
                },
                {
                    'icon': '1',
                    'macro': [
                        {
                            'text': KeyCode.KP_1,
                        },
                    ]
                },
                {
                    'icon': '2',
                    'macro': [
                        {
                            'text': KeyCode.KP_2,
                        },
                    ]
                },
                {
                    'icon': '3',
                    'macro': [
                        {
                            'text': KeyCode.KP_3,
                        },
                    ]
                },
                {
                    'icon': '0',
                    'macro': [
                        {
                            'text': KeyCode.KP_0,
                        },
                    ]
                },
                {
                    'icon': 'NUM',
                    'macro': [
                        {
                            'text': KeyCode.KP_NUM_LOCK,
                        },
                    ]
                },
                {
                    'icon': '.',
                    'macro': [
                        {
                            'text': '.',
                        },
                    ]
                },
            ]
        }
    ]


def get_full_modifiers(command_descriptor):
    right_meta = command_descriptor.get('right_meta', False)
    right_alt = command_descriptor.get('right_alt', False)
    right_shift = command_descriptor.get('right_shift', False)
    right_ctrl = command_descriptor.get('right_ctrl', False)
    left_meta = command_descriptor.get('left_meta', False)
    left_alt = command_descriptor.get('left_alt', False)
    left_shift = command_descriptor.get('left_shift', False)
    left_ctrl = command_descriptor.get('left_ctrl', False)

    return (right_meta, right_alt, right_shift, right_ctrl, left_meta, left_alt, left_shift, left_ctrl)


def do_input(keyboard, command_descriptor):
    print("Running Command:", command_descriptor['icon'])
    macro = command_descriptor['macro']

    if isinstance(macro, str) or isinstance(macro, int):
        macro = [{ 'text': macro }]

    for command in macro:
        print("   ", command)
        keyboard.set_modifiers(*get_full_modifiers(command))
        keyboard.send_report()

        if isinstance(command['text'], list):
            for c in command['text']:
                keyboard.input(c)
        else:
            keyboard.input(command['text'])

    keyboard.set_modifiers(False, False, False, False, False, False, False, False)
    keyboard.send_report()



def build_keypad(x_count, y_count, display_bounds):
    M5.Display.setRotation(2)

    #Display bounds: [x, y, width, height]

    [DISPLAY_MIN_X, DISPLAY_MIN_Y, DISPLAY_WIDTH, DISPLAY_HEIGHT] = display_bounds

    square_width_with_padding = DISPLAY_WIDTH // x_count
    square_height_with_padding = DISPLAY_HEIGHT // y_count

    padding = square_width_with_padding // 5
    padding_y = square_height_with_padding // 5

    rect_width = square_width_with_padding - padding
    rect_height = square_height_with_padding - padding_y

    bg_colour = 0x333333
    fg_colour = 0xffffff

    rects = []
    for y_index in range(y_count):
        y_offset = DISPLAY_MIN_Y
        y_offset += padding_y // 2
        y_offset += y_index * square_height_with_padding

        for x_index in range(x_count):
            x_offset = DISPLAY_MIN_X
            x_offset += padding // 2
            x_offset += x_index * square_width_with_padding

            rects.append([x_offset, y_offset, rect_width, rect_height, bg_colour, fg_colour])

    return rects


def build_layers(layer_names):
    DISPLAY_WIDTH = M5.Display.width()
    DISPLAY_HEIGHT = M5.Display.height()

    rect_width_with_padding = DISPLAY_WIDTH // len(layer_names)
    padding = rect_width_with_padding // 5

    rect_height = 50
    rect_width = rect_width_with_padding - padding

    bg_colour = 0x333333
    fg_colour = 0xffffff

    y_offset = DISPLAY_HEIGHT - rect_height

    rects = []
    for x_index in range(len(layer_names)):
        x_offset = padding // 2
        x_offset += x_index * rect_width_with_padding

        rects.append([x_offset, y_offset, rect_width, rect_height, bg_colour, fg_colour])

    return rects


class MacropadPage(avahw_display.Page):
    _layer = None
    _keyboard = None
    _all_layers = None
    _page_manager = None

    def __init__(self, x, y, width, height, layer, keyboard, all_layers, page_manager):
        super().__init__(x, y, width, height)

        self._layer = layer
        self._keyboard = keyboard
        self._all_layers = all_layers
        self._page_manager = page_manager


    def virtual_render(self, ui, x, y, screen_width, screen_height):
        key_coord_definitions = build_keypad(x_count = self._layer['columns'], y_count = self._layer['rows'], display_bounds = [0, 0, screen_width, screen_height - 50])

        key_coord_definitions = key_coord_definitions[:len(self._layer['commands'])]

        layer_button_coord_definitions = build_layers(self._all_layers)

        font = Widgets.FONTS.Montserrat24
        for rect, command in zip(key_coord_definitions, self._layer['commands']):
            [x, y, width, height, bg_colour, fg_colour] = rect

            text = command['icon']

            rect = avahw_display.EventLabeledRectangle(ui, text, x, y, width, height, 1.0, fg_colour, bg_colour, font)

            rect.onclick.subscribe(self.build_button_press_handler(command))


        for rect, layer in zip(layer_button_coord_definitions, self._all_layers):
            [x, y, width, height, bg_colour, fg_colour] = rect

            text = layer['name']

            rect = avahw_display.EventLabeledRectangle(ui, text, x, y, width, height, 1.0, fg_colour, bg_colour, font)

            rect.onclick.subscribe(self.build_layer_press_handler(text))

    # Event handlers

    def build_button_press_handler(self, command):
        return lambda args: self.on_button_press(command)

    def on_button_press(self, command):
        M5.Speaker.tone(400, 25)
        do_input(self._keyboard, command)


    def build_layer_press_handler(self, layer_name):
        return lambda args: self.on_layer_press(layer_name)

    def on_layer_press(self, layer_name):
        print("Switching to layer:", layer_name)
        M5.Speaker.tone(400, 25)
        self._page_manager.switch_page(layer_name)

    # Periodic Tasks

    def virtual_define_periodic_tasks(self, task_coordinator):
        pass


def setup():
    # Basic setup
    M5.begin()
    M5.Display.setRotation(0)

    M5.Display.setBrightness(100)
    M5.Speaker.setVolume(100)

    #End Write first in case there is one pending
    M5.Display.endWrite()

    screen_width = M5.Display.width()
    screen_height = M5.Display.height()

    page_manager = avahw_display.PageManager()

    layers = get_layers()

    keyboard = Keyboard()

    for layer in layers:
        layer_page = MacropadPage(0, 0, screen_width, screen_height, layer, keyboard, layers, page_manager)
        page_manager.add_page(layer['name'], layer_page)

    page_manager.switch_page(layers[0]['name'])

    await page_manager.run()


async def main():
    await setup()


def start():
    try:
        asyncio.run(main())
    except (Exception, KeyboardInterrupt, asyncio.CancelledError) as e:
        try:
            from utility import print_error_msg
            print_error_msg(e)
        except ImportError:
            print("please update to latest firmware")
    finally:
        M5.Display.endWrite()

if __name__ == '__main__':
    start()