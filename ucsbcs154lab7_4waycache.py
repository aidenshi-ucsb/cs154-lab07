# ucsbcs154lab7_4waycache.py
# All Rights Reserved
# Copyright (c) 2022 Jonathan Balkind
# Distribution Prohibited

import pyrtl

pyrtl.core.set_debug_mode()

# Cache parameters:
# 32 bit addresses
# 4 ways
# 16 rows
# 16 bytes (4 words) per block

# Inputs
req_new = pyrtl.Input(bitwidth=1, name='req_new')       # High on cycles when a request is occurring
req_addr = pyrtl.Input(bitwidth=32, name='req_addr')    # Requested address
req_type = pyrtl.Input(bitwidth=1, name='req_type')     # 0 read, 1 write
req_data = pyrtl.Input(bitwidth=32, name='req_data')    # Only for writes

# Outputs
resp_hit = pyrtl.Output(bitwidth=1, name='resp_hit')    # Indicates whether there was a cache hit
resp_data = pyrtl.Output(bitwidth=32, name='resp_data') # If read request, return data at req_addr

# Memories
valid_0 = pyrtl.MemBlock(bitwidth=1, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='valid_0')
valid_1 = pyrtl.MemBlock(bitwidth=1, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='valid_1')
valid_2 = pyrtl.MemBlock(bitwidth=1, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='valid_2')
valid_3 = pyrtl.MemBlock(bitwidth=1, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='valid_3')

tag_0 = pyrtl.MemBlock(bitwidth=24, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='tag_0')
tag_1 = pyrtl.MemBlock(bitwidth=24, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='tag_1')
tag_2 = pyrtl.MemBlock(bitwidth=24, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='tag_2')
tag_3 = pyrtl.MemBlock(bitwidth=24, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='tag_3')

data_0 = pyrtl.MemBlock(bitwidth=128, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='data_0')
data_1 = pyrtl.MemBlock(bitwidth=128, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='data_1')
data_2 = pyrtl.MemBlock(bitwidth=128, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='data_2')
data_3 = pyrtl.MemBlock(bitwidth=128, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='data_3')

# To track which Way entry to replace next.
repl_way = pyrtl.MemBlock(bitwidth=2, addrwidth=4, max_read_ports=2, max_write_ports=1, asynchronous=True, name='repl_way')

# TODO: Declare your own WireVectors, MemBlocks, etc.

####################################################################################

req_index = req_addr[4:8]
req_tag = req_addr[8:32]
match_0 = valid_0[req_index] & (tag_0[req_index] == req_tag)
match_1 = valid_1[req_index] & (tag_1[req_index] == req_tag)
match_2 = valid_2[req_index] & (tag_2[req_index] == req_tag)
match_3 = valid_3[req_index] & (tag_3[req_index] == req_tag)

# TODO: Determine if hit or miss.
hit_result = req_new & (match_0 | match_1 | match_2 | match_3)
miss = req_new & ~hit_result

write_hit_0 = req_new & req_type & match_0
write_hit_1 = req_new & req_type & match_1
write_hit_2 = req_new & req_type & match_2
write_hit_3 = req_new & req_type & match_3

repl_way_of_index = repl_way[req_index]

replace_0 = miss & (repl_way_of_index == 0)
replace_1 = miss & (repl_way_of_index == 1)
replace_2 = miss & (repl_way_of_index == 2)
replace_3 = miss & (repl_way_of_index == 3)

repl_way[req_index] <<= pyrtl.MemBlock.EnabledWrite((repl_way_of_index + 1)[0:2], miss)

data_shift_amount = pyrtl.concat(req_addr[2:4], pyrtl.Const(0, bitwidth=5))

write_mask = pyrtl.select(hit_result, ~pyrtl.shift_left_logical(pyrtl.Const(0xffffffff, bitwidth=128), data_shift_amount), 0)
write_data = pyrtl.shift_left_logical(req_data.zero_extended(bitwidth=128), data_shift_amount)

replacement_data = pyrtl.select(req_type, write_data, pyrtl.Const(0, bitwidth=128))
data_0_write_data = pyrtl.select(replace_0, replacement_data, (data_0[req_index] & write_mask) | write_data)
data_1_write_data = pyrtl.select(replace_1, replacement_data, (data_1[req_index] & write_mask) | write_data)
data_2_write_data = pyrtl.select(replace_2, replacement_data, (data_2[req_index] & write_mask) | write_data)
data_3_write_data = pyrtl.select(replace_3, replacement_data, (data_3[req_index] & write_mask) | write_data)

data_0[req_index] <<= pyrtl.MemBlock.EnabledWrite(data_0_write_data, write_hit_0 | replace_0) 
data_1[req_index] <<= pyrtl.MemBlock.EnabledWrite(data_1_write_data, write_hit_1 | replace_1) 
data_2[req_index] <<= pyrtl.MemBlock.EnabledWrite(data_2_write_data, write_hit_2 | replace_2) 
data_3[req_index] <<= pyrtl.MemBlock.EnabledWrite(data_3_write_data, write_hit_3 | replace_3) 

valid_0[req_index] <<= pyrtl.MemBlock.EnabledWrite(1, replace_0)
valid_1[req_index] <<= pyrtl.MemBlock.EnabledWrite(1, replace_1)
valid_2[req_index] <<= pyrtl.MemBlock.EnabledWrite(1, replace_2)
valid_3[req_index] <<= pyrtl.MemBlock.EnabledWrite(1, replace_3)

tag_0[req_index] <<= pyrtl.MemBlock.EnabledWrite(req_tag, replace_0)
tag_1[req_index] <<= pyrtl.MemBlock.EnabledWrite(req_tag, replace_1)
tag_2[req_index] <<= pyrtl.MemBlock.EnabledWrite(req_tag, replace_2)
tag_3[req_index] <<= pyrtl.MemBlock.EnabledWrite(req_tag, replace_3)


# TODO: Determine output
resp_hit <<= hit_result
hit_data = pyrtl.WireVector(bitwidth=128, name='hit_data')

with pyrtl.conditional_assignment:
    with match_0:
        hit_data |= data_0[req_index]
    with match_1:
        hit_data |= data_1[req_index]
    with match_2:
        hit_data |= data_2[req_index]
    with match_3:
        hit_data |= data_3[req_index]
    with pyrtl.otherwise:
        hit_data |= 0

read_data = pyrtl.shift_right_logical(hit_data, data_shift_amount)[0:32]

resp_data <<= pyrtl.select(~req_type & hit_result, read_data, 0)

############################## SIMULATION ######################################

def TestNoRequest(simulation, trace, addr=1024):
    simulation.step({
        'req_new':0,
        'req_addr':addr,
        'req_type':0,
        'req_data':0,
    })

    assert(trace.trace["resp_hit"][-1] == 0)
    assert(trace.trace["resp_data"][-1] == 0)
    print("Passed No Request Case!")

# Precondition: addr is not already in the cache.
# Postcondition: There is a cache miss. 
def TestMiss(simulation, trace, addr = 0):
    simulation.step({
        'req_new':1,
        'req_addr':addr,
        'req_type':0,
        'req_data':0,
    })

    assert(trace.trace["resp_hit"][-1] == 0)
    assert(trace.trace["resp_data"][-1] == 0)

    print("Passed Miss Case!")

# Precondition: addr is already in the cache.
# Postcondition: There is a cache hit and the cache returns
# the expected word. 
def TestHit(simulation, trace, addr = 0, expected_data = 0):
    simulation.step({
        'req_new':1,
        'req_addr':addr,
        'req_type':0,
        'req_data':0,
    })

    assert(trace.trace["resp_hit"][-1] == 1)
    assert(trace.trace["resp_data"][-1] == expected_data) 

    print("Passed Hit Case!")

# Precondition: addr is already in the cache.
# Postcondition: The word located at memory address 'addr'
# has been replaced with 'new_data'.
def TestWrite(simulation, trace, addr=0, new_data=156):
    simulation.step({
        'req_new': 1,
        'req_addr': addr,
        'req_type': 1,
        'req_data': new_data,
    })

    assert(trace.trace["resp_hit"][-1] == 1)
    assert(trace.trace["resp_data"][-1] == 0) 

    # Read back the correct value
    simulation.step({
        'req_new': 1,
        'req_addr': addr,
        'req_type': 0,
        'req_data': 0,
    })

    assert(trace.trace["resp_hit"][-1] == 1)
    assert(trace.trace["resp_data"][-1] == new_data) 
    print("Passed Write Test!")

# Precondition: addr does not already hit in the cache.
# Postcondition: addr exists in the cache at the correct
# cache index
def TestCorrectIndex(simulation, trace, addr = 32):
    simulation.step({
        'req_new': 1,
        'req_addr': addr,
        'req_type': 0,
        'req_data': 0,
    })

    assert(trace.trace["resp_hit"][-1] == 0)
    assert(trace.trace["resp_data"][-1] == 0) 

    bin_addr = bin(addr)[2:]
    missing_bits = 32 - len(bin_addr)
    if missing_bits > 0:
        bin_addr = ("0" * missing_bits) + bin_addr

    cache_index = int("0b" + bin_addr[-8:-4], 2)
    addr_tag = int("0b" + bin_addr[:24], 2)

    tag_0_val = simulation.inspect_mem(tag_0).get(cache_index)
    tag_1_val = simulation.inspect_mem(tag_1).get(cache_index)
    tag_2_val = simulation.inspect_mem(tag_2).get(cache_index)
    tag_3_val = simulation.inspect_mem(tag_3).get(cache_index)

    assert((tag_0_val == addr_tag) or (tag_1_val == addr_tag) or (tag_2_val == addr_tag) or (tag_3_val == addr_tag))

    # Ensure that we hit in the next cycle.
    simulation.step({
        'req_new': 1,
        'req_addr': addr,
        'req_type': 0,
        'req_data': 0,
    })

    assert(trace.trace["resp_hit"][-1] == 1)
    assert(trace.trace["resp_data"][-1] == 0) 

    print("Passed Correct Index Test!")

sim_trace = pyrtl.SimulationTrace()
sim = pyrtl.Simulation(tracer=sim_trace)

TestNoRequest(sim, sim_trace)
TestMiss(sim, sim_trace)
TestHit(sim, sim_trace)
TestWrite(sim, sim_trace)
TestCorrectIndex(sim, sim_trace)

# Print trace
# sim_trace.render_trace(symbol_len=8)
