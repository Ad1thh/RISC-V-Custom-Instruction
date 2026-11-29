# Reproducible Vivado Tcl script to rebuild RISCV_Custom_Instruction project
set script_dir [file dirname [file normalize [info script]]]
set repo_root  [file normalize "$script_dir/.."]

create_project RISCV_Custom_Instruction "$repo_root/vivado_proj" -part xc7a100tcsg324-3 -force

add_files -fileset sources_1 [list \
    "$repo_root/rtl/picorv32.v" \
]
set_property top picorv32_axi [get_filesets sources_1]

add_files -fileset constrs_1 [list \
    "$repo_root/constrs/artix7.xdc" \
]

add_files -fileset sim_1 [list \
    "$repo_root/tb/testbench.v" \
    "$repo_root/firmware/firmware.hex" \
    "$repo_root/testbench_behav.wcfg" \
]
set_property top testbench [get_filesets sim_1]
set_property xsim.view "$repo_root/testbench_behav.wcfg" [get_filesets sim_1]

update_compile_order -fileset sources_1
update_compile_order -fileset sim_1
