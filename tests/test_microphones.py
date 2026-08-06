import sounddevice as sd

print("\nAvailable Audio Devices:\n")

devices = sd.query_devices()

for i, device in enumerate(devices):

    if device["max_input_channels"] > 0:

        print(
            f"{i}: {device['name']}"
        )

print("\nDefault Input Device:")

print(sd.default.device)