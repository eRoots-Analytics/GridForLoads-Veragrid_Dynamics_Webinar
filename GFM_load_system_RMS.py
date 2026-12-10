"""Run the GridForLoads grid-forming-load RMS case through the VeraGrid API.

The script opens the completed case of the webinar, solves the initial power
flow, runs the RMS simulation of every active events group stored in the file,
saves an overview plot per group and, optionally, runs the RMS small-signal
study of the initial operating point.

It is the scripted counterpart of the steps done by hand in
``RMS_GFM_load_practical_session.md``: the same file, the same studies and the
same solver settings, without opening the graphical user interface.
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
import numpy as np

import VeraGridEngine.api as gce
from VeraGridEngine.Devices.Branches.line import Line
from VeraGridEngine.Devices.Branches.switch import Switch
from VeraGridEngine.Devices.Events.rms_event import RmsEvent
from VeraGridEngine.Devices.Injections.generator import Generator
from VeraGridEngine.Devices.Injections.load import Load
from VeraGridEngine.Devices.Substation.bus import Bus
from VeraGridEngine.Devices.multi_circuit import MultiCircuit
from VeraGridEngine.Simulations.PowerFlow.power_flow_results import PowerFlowResults
from VeraGridEngine.Simulations.Rms.rms_driver import RmsSimulationDriver
from VeraGridEngine.Simulations.Rms.rms_options import RmsOptions
from VeraGridEngine.Simulations.Rms.rms_results import RmsResults
from VeraGridEngine.Simulations.SmallSignalStabilityRms.small_signal_driver import SmallSignalStabilityRmsDriver
from VeraGridEngine.Simulations.SmallSignalStabilityRms.small_signal_options import RmsSmallSignalStabilityOptions
from VeraGridEngine.Utils.Symbolic.block import Block
from VeraGridEngine.Utils.Symbolic.symbolic import Var
from VeraGridEngine.enumerations import DynamicIntegrationMethod, RmsInitializationMethod


class NamedSignal:
    """One plotted signal: the symbolic variable name to look for and how to show it."""

    __slots__ = ("variable_name", "label", "scale")

    def __init__(self, variable_name: str, label: str, scale: float) -> None:
        """Store the description of one signal.

        :param variable_name: Exact symbolic name of the variable in the dynamic models.
        :param label: Legend text.
        :param scale: Factor applied to the stored values before plotting.
        """
        self.variable_name: str = variable_name
        self.label: str = label
        self.scale: float = scale


def build_power_flow_options() -> gce.PowerFlowOptions:
    """Build the power-flow options of the practical session.

    The dynamic states are initialized from this solution, so its residual is
    the initial imbalance of the island: the tolerance is tighter than usual.

    :return: Power-flow options.
    """
    return gce.PowerFlowOptions(
        solver_type=gce.SolverType.NR, retry_with_other_methods=True,
        tolerance=1e-12, max_iter=50, verbose=0, control_q=False,
        distributed_slack=False, ignore_single_node_islands=False,
    )


def build_rms_options(simulation_time: float, time_step: float) -> RmsOptions:
    """Build the RMS options of the practical session.

    They are the options offered by the RMS settings page of the user
    interface: fixed-step Backward Euler and explicit initialization.

    :param simulation_time: Simulated time in seconds.
    :param time_step: Fixed integration step in seconds.
    :return: RMS simulation options.
    """
    return RmsOptions(
        simulation_time=simulation_time, time_step=time_step, tolerance=1e-6,
        integration_method=DynamicIntegrationMethod.DaeBackEuler,
        initialization_method=RmsInitializationMethod.Explicit,
    )


def collect_block_variables(block: Block, variables: list[Var]) -> None:
    """Append every variable of a block hierarchy to a list.

    Blocks are visited depth first, so the variables of the outer block come
    before those of its children.

    :param block: Root of the hierarchy to visit.
    :param variables: List that receives the variables.
    :return: None.
    """
    var_groups: list[list[Var]] = list((block.state_vars, block.algebraic_vars, block.in_vars, block.out_vars))
    var_group: list[Var]
    for var_group in var_groups:
        var: Var
        for var in var_group:
            variables.append(var)
    child: Block
    for child in block.children:
        collect_block_variables(block=child, variables=variables)


def collect_device_variables(grid: MultiCircuit) -> list[Var]:
    """Collect the variables of every device dynamic model of the circuit.

    :param grid: Circuit with the RMS models already assigned.
    :return: Variables of generators, loads, lines and switches, in that order.
    """
    variables: list[Var] = list()
    # Injections and branches are visited separately because they are stored
    # in different lists of the circuit.
    generator: Generator
    for generator in grid.generators:
        collect_block_variables(block=generator.rms_model, variables=variables)
    load: Load
    for load in grid.loads:
        collect_block_variables(block=load.rms_model, variables=variables)
    line: Line
    for line in grid.lines:
        collect_block_variables(block=line.rms_model, variables=variables)
    switch: Switch
    for switch in grid.switch_devices:
        collect_block_variables(block=switch.rms_model, variables=variables)
    return variables


def result_time(results: RmsResults) -> np.ndarray:
    """Convert the results time axis to seconds.

    :param results: Completed RMS results.
    :return: Elapsed seconds.
    """
    raw: np.ndarray = np.asarray(results.time_array)
    if np.issubdtype(raw.dtype, np.datetime64):
        seconds: np.ndarray = ((raw - raw[0]) / np.timedelta64(1, "s")).astype(float)
    else:
        seconds = raw.astype(float)
    return seconds


def series_by_name(results: RmsResults, variables: list[Var], variable_name: str, group_index: int) -> np.ndarray | None:
    """Read the time series of the first simulated variable with a given name.

    Connected ports share one variable, so the same name can appear in several
    blocks; all of them point to the same result column.

    :param results: Completed RMS results.
    :param variables: Variables of the device models.
    :param variable_name: Exact symbolic name.
    :param group_index: Index of the events group.
    :return: Signal values, or ``None`` when no simulated variable has that name.
    """
    values: np.ndarray | None = None
    var: Var
    for var in variables:
        if values is None and var.name == variable_name:
            column: int | None = results.uid2idx.get(var.uid, None)
            if column is None:
                pass
            else:
                values = np.asarray(results.values[:, column, group_index], dtype=float)
        else:
            pass
    return values


def plot_named_signals(axes: Axes, time_axis: np.ndarray, results: RmsResults, variables: list[Var],
                       signals: list[NamedSignal], group_index: int, y_label: str) -> None:
    """Draw several named signals on one axes.

    A name that is not found is reported and skipped: the script then still
    works with a case assembled by hand that uses other variable names.

    :param axes: Target axes.
    :param time_axis: Time in seconds.
    :param results: Completed RMS results.
    :param variables: Variables of the device models.
    :param signals: Signals to draw.
    :param group_index: Index of the events group.
    :param y_label: Label of the vertical axis.
    :return: None.
    """
    signal: NamedSignal
    for signal in signals:
        values: np.ndarray | None = series_by_name(results=results, variables=variables,
                                                    variable_name=signal.variable_name, group_index=group_index)
        if values is None:
            print("Variable not found in the dynamic models, not plotted: " + signal.variable_name)
        else:
            axes.plot(time_axis, values * signal.scale, label=signal.label)
    axes.set_ylabel(y_label)
    axes.grid(True)
    axes.legend(loc="best")


def plot_group(grid: MultiCircuit, results: RmsResults, variables: list[Var], group_index: int, output_path: Path) -> None:
    """Save the overview figure of one events group.

    :param grid: Simulated circuit.
    :param results: Completed RMS results.
    :param variables: Variables of the device models.
    :param group_index: Index of the events group.
    :param output_path: Image file to write.
    :return: None.
    """
    time_axis: np.ndarray = result_time(results)
    figure: Figure
    all_axes: np.ndarray
    figure, all_axes = plt.subplots(4, 1, figsize=(11, 11), sharex=True)

    # Active power: both plants report the power they inject at their bus, so
    # the load consumption is the negative of its variable.
    power_signals: list[NamedSignal] = list((
        NamedSignal(variable_name="res_p", label="RES injection", scale=1.0),
        NamedSignal(variable_name="gfl_p", label="GFM-load consumption", scale=-1.0),
    ))
    plot_named_signals(axes=all_axes[0], time_axis=time_axis, results=results, variables=variables,
                       signals=power_signals, group_index=group_index, y_label="Active power [pu]")

    # Frequencies are stored as angular frequencies in rad/s.
    frequency_signals: list[NamedSignal] = list((
        NamedSignal(variable_name="res_tr_w", label="RES control frame", scale=1.0 / (2.0 * math.pi)),
        NamedSignal(variable_name="gfl_lag_w", label="GFM load (LAGFM)", scale=1.0 / (2.0 * math.pi)),
    ))
    plot_named_signals(axes=all_axes[1], time_axis=time_axis, results=results, variables=variables,
                       signals=frequency_signals, group_index=group_index, y_label="Frequency [Hz]")

    # Bus voltage magnitudes come from the bus models, not from the devices.
    bus: Bus
    for bus in grid.buses:
        bus_variables: list[Var] = list()
        collect_block_variables(block=bus.rms_model, variables=bus_variables)
        bus_voltage: np.ndarray | None = series_by_name(results=results, variables=bus_variables,
                                                         variable_name="Vm", group_index=group_index)
        if bus_voltage is None:
            pass
        else:
            all_axes[2].plot(time_axis, bus_voltage, label=bus.name)
    all_axes[2].set_ylabel("Bus voltage [pu]")
    all_axes[2].grid(True)
    all_axes[2].legend(loc="best")

    # DC-link voltage of the load and the close command of the synchronizer.
    load_signals: list[NamedSignal] = list((
        NamedSignal(variable_name="gfl_vdc", label="GFM-load DC-link voltage [pu]", scale=1.0),
        NamedSignal(variable_name="breaker_closed_sy", label="S0 close command", scale=1.0),
    ))
    plot_named_signals(axes=all_axes[3], time_axis=time_axis, results=results, variables=variables,
                       signals=load_signals, group_index=group_index, y_label="DC link / breaker")
    all_axes[3].set_xlabel("Time [s]")

    figure.tight_layout()
    figure.savefig(str(output_path), dpi=150)
    plt.close(figure)


def run_small_signal(grid: MultiCircuit, rms_options: RmsOptions, power_flow: PowerFlowResults,
                     assessment_time: float) -> None:
    """Run the RMS small-signal study at one instant of the event sequence and print its modes.

    :param grid: Circuit with the RMS models already assigned.
    :param rms_options: RMS options used to simulate up to the assessment time.
    :param power_flow: Converged initial power flow.
    :param assessment_time: Instant in seconds at which the model is linearized.
    :return: None.
    """
    # k=0 selects the dense solver, which returns every mode.
    small_signal_options: RmsSmallSignalStabilityOptions = RmsSmallSignalStabilityOptions(
        k=0, ss_assessment_time=assessment_time,
    )
    driver: SmallSignalStabilityRmsDriver = SmallSignalStabilityRmsDriver(
        grid=grid, rms_options=rms_options, sss_options=small_signal_options, pf_results=power_flow,
    )
    # The driver simulates up to the assessment time without events unless a
    # group is attached. The operating point of interest only exists after the
    # demand ramp and the RES handover, so the first events group is attached.
    if len(grid.rms_events_groups) > 0:
        driver.problem.set_events_group(grid.rms_events_groups[0])
    else:
        print("The case has no events group: the modes describe the initial operating point.")
    driver.run()
    eigenvalues: np.ndarray = np.asarray(driver.results.eigenvalues)
    participation: np.ndarray = np.abs(np.asarray(driver.results.participation_factors))
    state_variables: list[Var] = list(driver.problem.state_vars)
    # Sorted from the least damped (largest real part) to the most damped.
    order: np.ndarray = np.argsort(-eigenvalues.real)
    print("RMS small-signal modes at " + str(assessment_time) + " s: " + str(eigenvalues.size))
    mode_index: int
    for mode_index in order:
        eigenvalue: complex = complex(eigenvalues[mode_index])
        frequency_hz: float = abs(eigenvalue.imag) / (2.0 * math.pi)
        modulus: float = abs(eigenvalue)
        # The damping ratio is undefined for the modes at the origin.
        if modulus > 1e-6:
            damping_ratio: float = -eigenvalue.real / modulus
        else:
            damping_ratio = float("nan")
        # The state with the largest participation factor names the mode.
        dominant_state: Var = state_variables[int(np.argmax(participation[:, mode_index]))]
        print(f"  {eigenvalue.real:14.5f} {eigenvalue.imag:+14.5f}j   {frequency_hz:9.4f} Hz"
              f"   damping {damping_ratio:7.4f}   {dominant_state.name}")


def add_generator_parameter_event(grid: MultiCircuit, generator_name: str, block_name: str, parameter_name: str,
                                  event_time: float, value: float) -> bool:
    """Add a step event on one model parameter of a generator to the first events group.

    :param grid: Circuit that owns the generator and the events group.
    :param generator_name: Name of the generator.
    :param block_name: Name of the block of its RMS model that owns the parameter.
    :param parameter_name: Exact symbolic name of the parameter.
    :param event_time: Time of the step in seconds.
    :param value: New absolute value of the parameter.
    :return: True when the event was added.
    """
    added: bool = False
    generator: Generator
    for generator in grid.generators:
        if generator.name == generator_name and len(grid.rms_events_groups) > 0:
            block: Block
            for block in generator.rms_model.get_all_blocks():
                if block.name == block_name:
                    parameter: Var
                    for parameter in block.event_dict.keys():
                        # Several blocks can own a parameter of the same name,
                        # so the block name is part of the search.
                        if parameter.name == parameter_name and not added:
                            grid.add_rms_event(RmsEvent(
                                name=generator_name + " " + parameter_name, device=generator, parameter=parameter,
                                time=event_time, value=value, group=grid.rms_events_groups[0],
                            ))
                            added = True
                        else:
                            pass
                else:
                    pass
        else:
            pass
    return added


def main() -> int:
    """Open the completed case, run its studies and save the plots.

    :return: 0 on success, 1 when the power flow fails and 2 when the RMS simulation stops early.
    """
    # Settings of the run. The 1 ms step is the one used in the live session;
    # 0.00025 s reproduces the reference results at about four times the run time.
    simulation_time: float = 8.0
    time_step: float = 0.001
    run_small_signal_study: bool = True
    # Steady state between the RES handover (2.0 s) and the resistor step
    # (3.0 s): the load forms the island and the RES follows it.
    small_signal_assessment_time: float = 2.95
    # Step 10 of the practical session: the proportional gain of the RES PLL
    # is stepped down after the handover, which makes the 10 Hz mode unstable.
    run_mode_excitation_study: bool = True
    excitation_time: float = 2.6
    excitation_pll_kp: float = 15.0

    repository_directory: Path = Path(__file__).resolve().parent
    case_path: Path = repository_directory / "system" / "complete_RMS_GFMload_case.veragrid"
    output_directory: Path = repository_directory / "GFM_load_system_plots"

    grid: MultiCircuit = gce.open_file(str(case_path))
    power_flow: PowerFlowResults = gce.power_flow(grid, build_power_flow_options())
    power_flow_converged: bool = bool(np.all(np.asarray(power_flow.converged)))
    if power_flow_converged:
        rms_options: RmsOptions = build_rms_options(simulation_time=simulation_time, time_step=time_step)
        driver: RmsSimulationDriver = RmsSimulationDriver(grid=grid, options=rms_options, pf_results=power_flow)
        driver.run()
        results: RmsResults = driver.results
        variables: list[Var] = collect_device_variables(grid)
        output_directory.mkdir(parents=True, exist_ok=True)
        # The driver simulates every events group of the file; each one is a
        # separate layer of the results.
        group_index: int
        for group_index in range(results.values.shape[2]):
            plot_path: Path = output_directory / ("events_group_" + str(group_index) + ".png")
            plot_group(grid=grid, results=results, variables=variables, group_index=group_index, output_path=plot_path)
            print("Plot saved to: " + str(plot_path))
        rms_converged: bool = bool(np.all(results.converged))
        if rms_converged:
            print("RMS simulation converged and reached " + str(simulation_time) + " s")
            return_code: int = 0
        else:
            print("RMS simulation stopped early; the plots show a partial trajectory.")
            return_code = 2
        if run_small_signal_study:
            run_small_signal(grid=grid, rms_options=rms_options, power_flow=power_flow,
                             assessment_time=small_signal_assessment_time)
        else:
            pass
        if run_mode_excitation_study:
            event_added: bool = add_generator_parameter_event(
                grid=grid, generator_name="agreggated RES", block_name="RMS PLL", parameter_name="pll_kp",
                event_time=excitation_time, value=excitation_pll_kp,
            )
            if event_added:
                print("Event added: pll_kp of the RES PLL = " + str(excitation_pll_kp) + " at " + str(excitation_time) + " s")
                # The same study now predicts the mode with the new gain...
                run_small_signal(grid=grid, rms_options=rms_options, power_flow=power_flow,
                                 assessment_time=small_signal_assessment_time)
                # ...and the time-domain simulation shows whether it is excited.
                excitation_driver: RmsSimulationDriver = RmsSimulationDriver(
                    grid=grid, options=rms_options, pf_results=power_flow,
                )
                excitation_driver.run()
                excitation_path: Path = output_directory / "mode_excitation.png"
                plot_group(grid=grid, results=excitation_driver.results, variables=variables, group_index=0,
                           output_path=excitation_path)
                print("Plot saved to: " + str(excitation_path))
            else:
                print("The RES PLL gain was not found: mode excitation study skipped.")
        else:
            pass
    else:
        print("The initial power flow did not converge.")
        return_code = 1
    return return_code


if __name__ == "__main__":
    raise SystemExit(main())
else:
    pass
