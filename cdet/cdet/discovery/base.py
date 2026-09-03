from abc import ABC, abstractmethod

from cdet.core.models import CommandInfo


class DiscoveryProvider(ABC):

	@abstractmethod
	def discover(self) -> list[CommandInfo]:
		"""Discover commands available from this provider."""
		raise NotImplementedError
