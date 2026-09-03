from cdet.core.environment import (
	EnvironmentInfo,
	detect_environment,
)


class CommandService:

	def __init__(self):
		self.environment = detect_environment()

	def get_environment(self) -> EnvironmentInfo:
		return self.environment
