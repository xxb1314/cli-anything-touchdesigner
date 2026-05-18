parent = op("/project1")

noise = parent.op("agent_noise") or parent.create(NoiseTOP, name="agent_noise")
level = parent.op("agent_level") or parent.create(LevelTOP, name="agent_level")
null = parent.op("agent_out") or parent.create(NullTOP, name="agent_out")

level.inputConnectors[0].connect(noise)
null.inputConnectors[0].connect(level)

noise.par.resolutionw = 1280
noise.par.resolutionh = 720
level.par.brightness = 1.15
level.par.contrast = 1.25

print("Created /project1/agent_noise -> /project1/agent_level -> /project1/agent_out")
