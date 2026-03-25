from django.core.management.base import BaseCommand
from django.db import transaction
from ...models import Vessel
import threading

WITHDRAWAL_AMOUNT = 10


class Command(BaseCommand):
    help = "Simulate condition when withdrawing refrigerant from a vessel."

    def handle(self, *args, **kwargs):
        vessel = Vessel.objects.create(name="Test Vessel", content=50)
        self.stdout.write("Simulating condition...")
        self.run_simulation(vessel.id)

    def run_simulation(self, vessel_id):
        barrier = threading.Barrier(2)

        def withdraw(user_name):
            barrier.wait()
            with transaction.atomic():
                vessel = Vessel.objects.select_for_update().get(id=vessel_id)
                if vessel.content < WITHDRAWAL_AMOUNT:
                    self.stdout.write(
                        self.style.WARNING(
                            f"{user_name}: Vessel is empty, withdrawal not possible."
                        )
                    )
                    return
                vessel.content -= WITHDRAWAL_AMOUNT
                vessel.save()
                self.stdout.write(
                    self.style.SUCCESS(
                        f"{user_name}: Successfully withdrew {WITHDRAWAL_AMOUNT} kg."
                    )
                )

        t1 = threading.Thread(target=withdraw, args=("User 1",))
        t2 = threading.Thread(target=withdraw, args=("User 2",))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        vessel = Vessel.objects.get(id=vessel_id)
        self.stdout.write(f"Remaining content: {vessel.content} kg")