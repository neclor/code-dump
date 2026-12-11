using JuMP, Gurobi

# include("data.jl")

model = Model(Gurobi.Optimizer)

# ======= Drills ======= #

mining_speed = 0.5

@variable(model, iron_drills >= 0)
@variable(model, copper_drills >= 0)
@variable(model, coal_drills >= 0)

@expession(model, drills, iron_drills + copper_drills + coal_drills)

@constraint(model, drills <= 50)

@expession(model, iron_ore_production, iron_drills * mining_speed)
@expession(model, copper_ore_production, copper_drills * mining_speed)
@expession(model, coal_production, coal_drills * mining_speed)

# ======= Processing ======= #

furnace_coal_ps = 0.0225
furnace_ore_ps = 0.3125
furnace_prod_ps = 0.3125

@variable(model, iron_furnaces >= 0)
@expression(model, iron_ore_consumption, iron_furnaces * furnace_ore_ps)
@constraint(model, iron_ore_consumption <= iron_ore_production)
@expession(model, iron_plate_production, iron_furnaces * furnace_prod_ps)

@variable(model, copper_furnaces >= 0)
@expression(model, copper_ore_consumption, copper_furnaces * furnace_ore_ps)
@constraint(model, copper_ore_consumption <= copper_ore_production)
@expession(model, copper_plate_production, copper_furnaces * furnace_prod_ps)

@expression(model, furnaces, iron_furnaces + copper_furnaces)
@expression(model, coal_consumption, furnaces * furnace_coal_ps)
@constraint(model, coal_consumption <= coal_production)

# ======= Copper wire ======= #

copper_wire_plate_ps = 1
copper_wire_production_ps = 2

@variable(model, copper_wire_machines >= 0)
@expression(model, copper_plate_consumption, copper_wire_machines * copper_wire_plate_ps)
@constraint(model, copper_plate_consumption <= copper_plate_production)
@expession(model, copper_wire_production, copper_wire_machines * copper_wire_production_ps)

# ======= Green electronic ======= #

green_elec_iron_plate_ps = 1
green_elec_copper_wire_ps = 3
green_elec_production_ps = 1

@variable(model, green_elec_machines >= 0)
@expression(model, iron_plate_consumption, green_elec_machines * green_elec_iron_plate_ps)
@expression(model, copper_wire_consumption, green_elec_machines * green_elec_copper_wire_ps)
@constraint(model, iron_plate_consumption <= iron_plate_production)
@constraint(model, copper_wire_consumption <= copper_wire_production)

@expression(model, green_elec_production, green_elec_machines * green_elec_production_ps)



# ======= Objective ======= #

@expression(model, profit, revenue - crop_cost - pumping_cost - hire_cost)

@objective(model, Max, profit)

optimize!(model)

if termination_status(model) != MOI.OPTIMAL
    error("No optimal solution found: $(termination_status(model))")
end
