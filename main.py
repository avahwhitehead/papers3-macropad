import os, sys, io
import M5
from M5 import *
import asyncio
from usb.device.keyboard import Keyboard
from usb.device.hid import KeyCode
from utility import print_error_msg

import math
import network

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

    colour = 0x333333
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

            rects.append([x_offset, y_offset, rect_width, rect_height, fg_colour, colour])

    return rects


def build_layers(layer_names):
    DISPLAY_WIDTH = M5.Display.width()
    DISPLAY_HEIGHT = M5.Display.height()

    rect_width_with_padding = DISPLAY_WIDTH // len(layer_names)
    padding = rect_width_with_padding // 5

    rect_height = 50
    rect_width = rect_width_with_padding - padding

    colour = 0x333333
    fg_colour = 0xffffff

    y_offset = DISPLAY_HEIGHT - rect_height

    rects = []
    for x_index in range(len(layer_names)):
        x_offset = padding // 2
        x_offset += x_index * rect_width_with_padding

        rects.append([x_offset, y_offset, rect_width, rect_height, fg_colour, colour])

    return rects


def is_point_in_rect(touch_x, touch_y, rect):
    [x, y, width, height, bg_colour, fg_colour] = rect
    if x <= touch_x <= x + width:
        if y <= touch_y <= y + height:
            return True
    return False


def render_keys(key_coord_definitions, commands):
    font = Widgets.FONTS.Montserrat24

    for rect, command in zip(key_coord_definitions, commands):
        [x, y, width, height, bg_colour, fg_colour] = rect

        text = command['icon']

        text_width = M5.Display.textWidth(text, font)
        text_height = M5.Display.fontHeight(font)

        Widgets.Rectangle(x, y, width, height, bg_colour, fg_colour)

        Widgets.Label(text, x + (width // 2) - (text_width // 2), y + (height // 2) - (text_height // 2), 1.0, bg_colour, fg_colour, font)


def render_layer_buttons(key_coord_definitions, layers):
    font = Widgets.FONTS.Montserrat24

    for rect, layer in zip(key_coord_definitions, layers):
        [x, y, width, height, bg_colour, fg_colour] = rect

        text = layer['name']

        text_width = M5.Display.textWidth(text, font)
        text_height = M5.Display.fontHeight(font)

        Widgets.Rectangle(x, y, width, height, bg_colour, fg_colour)

        Widgets.Label(text, x + (width // 2) - (text_width // 2), y + (height // 2) - (text_height // 2), 1.0, bg_colour, fg_colour, font)



def render(layers, current_layer, do_render_layer_buttons):
    DISPLAY_WIDTH = M5.Display.width()
    DISPLAY_HEIGHT = M5.Display.height()

    rects = build_keypad(x_count = current_layer['columns'], y_count = current_layer['rows'], display_bounds = [0, 0, DISPLAY_WIDTH, DISPLAY_HEIGHT - 50])

    layer_rects = build_layers(layers)

    rects = rects[:len(current_layer['commands'])]

    render_keys(rects, current_layer['commands'])

    if do_render_layer_buttons:
        render_layer_buttons(layer_rects, layers)

    return rects, layer_rects


async def main():
    M5.begin()
    Widgets.setRotation(0)
    Widgets.fillScreen(0xeeeeee)

    keyboard = Keyboard()

    layers = get_layers()

    current_layer = layers[0]
    commands = current_layer['commands']

    key_position_definitions, layer_key_position_definitions = render(layers, current_layer, do_render_layer_buttons = True)

    M5.Speaker.setVolume(100);

    while True:
        await asyncio.sleep_ms(10)
        M5.update()

        count = M5.Touch.getCount()
        for touch_index in range(count):
            (deltaX, deltaY, distanceX, distanceY, isPressed, wasPressed, wasClicked, isReleased, wasReleased, isHolding, wasHold) = M5.Touch.getDetail(touch_index)

            if not wasReleased:
                continue

            touch_x = M5.Touch.getX()
            touch_y = M5.Touch.getY()

            for i, rect in enumerate(key_position_definitions):
                if not is_point_in_rect(touch_x, touch_y, rect):
                    continue

                M5.Speaker.tone(400, 25);
                do_input(keyboard, commands[i])


            for i, rect in enumerate(layer_key_position_definitions):
                if not is_point_in_rect(touch_x, touch_y, rect):
                    continue

                print("Layer key pressed: " + layers[i]['name'])

                M5.Speaker.tone(400, 25)

                current_layer = layers[i]
                commands = current_layer['commands']

                # TODO: Only clear grid squares
                Widgets.fillScreen(0xeeeeee)

                key_position_definitions, layer_key_position_definitions = render(layers, current_layer, do_render_layer_buttons = True)
                break
            else:
                continue
            break


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (asyncio.CancelledError) as e:
        M5.Display.setFont(Widgets.FONTS.Montserrat24)
        print_error_msg(e)
    except (KeyboardInterrupt) as e:
        pass
    except ImportError:
        print("please update to latest firmware")
    except (Exception) as e:
        M5.Display.setFont(Widgets.FONTS.Montserrat24)
        print_error_msg(e)
    finally:
        pass

