from __future__ import annotations

import logging

from __PKG__.models import ContactIn
from __PKG__.repositories import MessageRepository

log = logging.getLogger(__name__)


class SpamRejectedError(Exception):
    pass


class ContactService:
    def __init__(self, repository: MessageRepository) -> None:
        self.repository = repository

    def submit(self, contact: ContactIn) -> int:
        if contact.website:
            log.info("Honeypot triggered; message dropped")
            raise SpamRejectedError
        message_id = self.repository.add(contact)
        log.info("Contact message %s stored", message_id)
        return message_id
