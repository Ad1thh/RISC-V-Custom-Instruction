param(
    [string]$VivadoBin = "C:\AMDDesignTools\2025.2.1\Vivado\bin",
    [switch]$Gui
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $RepoRoot

try {
    $xvlog = Join-Path $VivadoBin "xvlog.bat"
    $xelab = Join-Path $VivadoBin "xelab.bat"
    $xsim  = Join-Path $VivadoBin "xsim.bat"

    if (-not (Test-Path $xvlog)) {
        throw "Vivado xvlog not found at '$xvlog'. Pass -VivadoBin <path-to-Vivado-bin>."
    }

    & $xvlog --work xil_defaultlib "rtl/picorv32.v" "tb/testbench.v"
    if ($LASTEXITCODE -ne 0) { throw "xvlog failed with exit code $LASTEXITCODE" }

    & $xelab --debug typical --relax -L xil_defaultlib xil_defaultlib.testbench -s testbench_sim
    if ($LASTEXITCODE -ne 0) { throw "xelab failed with exit code $LASTEXITCODE" }

    if ($Gui) {
        & $xsim testbench_sim -gui -view "testbench_behav.wcfg"
    } else {
        $output = & $xsim testbench_sim -runall -testplusarg noerror 2>&1 | Out-String
        Write-Output $output
        if ($LASTEXITCODE -ne 0) { throw "xsim failed with exit code $LASTEXITCODE" }
        if ($output -notmatch "ALL TESTS PASSED\.") {
            throw "Simulation finished without 'ALL TESTS PASSED.'"
        }
    }
} finally {
    Pop-Location
}
