-- SPDX-License-Identifier: MIT
-- ytx705: the tablet stands in landscape on its kickstand, and the panel is
-- mounted upside down. Loaded last by omamobile-shell's hypr/phone.lua.
hl.monitor({ output = "DSI-1", mode = "1200x1920@60", position = "0x0", scale = 1.5, transform = 3 })
hl.config({ input = { touchdevice = { transform = 3, output = "DSI-1" } } })
