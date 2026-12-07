"""Give the parallel resistor its RMS model from the VeraGrid Scripting tab (Step 2 of the practical session).

Paste this file in the script editor of the Scripting tab and run it. The
console of that tab already provides ``circuit``, the case that is open in
the user interface, so nothing is loaded from disk here.
"""
from VeraGridEngine.Devices.Dynamic.rms_template import RmsModelTemplate
from VeraGridEngine.Devices.Injections.load import Load
from VeraGridEngine.Templates.Rms.load_characteristics.load_rms_template import (
    get_voltage_dependent_power_rms_template,
)
from VeraGridEngine.Utils.Symbolic.templates_common_functions import set_rms_model
from VeraGridEngine.enumerations import VoltageDependentPowerModel

# Find the device by its name in the open case.
resistor: Load = [load for load in circuit.loads if load.name == "Parallel load"][0]

# Build a constant-impedance model: its power follows P0 (Vm / V0)^2, which is
# what a resistor does. P0 is initialized from the power flow, where this load
# has P = 0, so the resistor starts disconnected.
template: RmsModelTemplate = get_voltage_dependent_power_rms_template(
    vfactory=circuit.var_factory,
    voltage_model=VoltageDependentPowerModel.ConstantImpedance,
    name="Parallel disturbance resistor RMS",
)

# Connect the model to the bus of the device and store it in the device.
set_rms_model(resistor, template.block, circuit.var_factory)

# The parameters that RMS events can change: P0, Q0 and V0.
print(resistor.rms_model.name, [parameter.name for parameter in resistor.rms_model.event_dict])
