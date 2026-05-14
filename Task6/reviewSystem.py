class NotificationService:
    # Handles outward communication to the submitter based on final evaluation states.

    def notifyAcceptance(self):
        # Send acceptance notification to the submitter.
        print("[NotificationService] notifyAcceptance()")

    def notifyRejection(self):
        # Send rejection notification to the submitter.
        print("[NotificationService] notifyRejection()")

    def notifyRevision(self):
        # Send revision request notification to the submitter.
        print("[NotificationService] notifyRevision()")


class Database:
    # Simulates the persistence layer for data storage and retrieval.

    def saveSubmission(self, data):
        # Persist submission data and return a confirmation token.
        print(f"[Database] saveSubmission('{data}')")
        return "confirmation"

    def fetchReviewers(self):
        # Load the raw list of all available reviewers from storage.
        print("[Database] fetchReviewers()")
        return ["Reviewer A", "Reviewer B"]

    def saveScore(self, score):
        # Persist each reviewer's score for traceability.
        print(f"[Database] saveScore({score})")


class Validator:
    # Encapsulates early-stage validation rules for incoming payloads.

    def validateFormat(self, data):
        # Validate the submission payload format and return a status string.
        print(f"[Validator] validateFormat('{data}')")
        return "valid"


class Reviewer:
    # Domain entity representing an individual reviewer.

    def __init__(self, name):
        self.name = name

    def assignReview(self):
        # Assign a review task to the reviewer and log the assignment.
        print(f"[Reviewer: {self.name}] assignReview()")

    def submitScore(self, score):
        # Return the score the reviewer submits.
        print(f"[Reviewer: {self.name}] submitScore({score})")
        return score


class ReviewerManager:
    # Domain service responsible for filtering and preparing reviewer candidates.

    def __init__(self, database):
        self.database = database

    def getAvailableReviewers(self):
        # Orchestrate the fetching and filtering of reviewers.
        print("[ReviewerManager] getAvailableReviewers()")

        reviewerList = self.database.fetchReviewers()

        # Apply internal business rules to narrow down the candidate list.
        reviewerList = self.filterConflicts(reviewerList)
        reviewerList = self.checkWorkload(reviewerList)

        # Convert the filtered strings into actual Reviewer objects.
        return [Reviewer(name) for name in reviewerList]

    def filterConflicts(self, reviewerList):
        # Filter out reviewers with conflicts of interest.
        print("[ReviewerManager] filterConflicts(reviewerList)")
        return reviewerList

    def checkWorkload(self, reviewerList):
        # Balance reviewer workload before assignment.
        print("[ReviewerManager] checkWorkload(reviewerList)")
        return reviewerList


class EvaluationManager:
    # Domain service responsible for computing scores and finalizing outcomes.

    def __init__(self, database):
        self.database = database

    def startEvaluation(self):
        # Begin the evaluation phase and log the transition.
        print("[EvaluationManager] startEvaluation()")

    def saveScore(self, score):
        # Forward the score to the database (Note: This is an architectural inefficiency).
        self.database.saveScore(score)

    def calculateAverage(self):
        # Compute the average score from all reviewers.
        print("[EvaluationManager] calculateAverage()")

    def checkConsensus(self):
        # Determine whether reviewers agree on the outcome.
        print("[EvaluationManager] checkConsensus()")

    def applyRules(self):
        # Apply business rules to derive the final decision.
        print("[EvaluationManager] applyRules()")
        return "accepted"


class SubmissionController:
    # The central orchestrator (Bloated Controller) managing the entire workflow.

    def __init__(self, validator, database, reviewer_manager, evaluation_manager, notification_service):
        # Initialize all collaborators used in the submission workflow.
        self.validator = validator
        self.database = database
        self.reviewer_manager = reviewer_manager
        self.evaluation_manager = evaluation_manager
        self.notification_service = notification_service
        self.ui = None

    def setUI(self, ui):
        # Link the boundary layer (UI) to this controller.
        self.ui = ui

    def submit(self, data, researcher):
        # Entry point for submission processing.
        print(f"[SubmissionController] submit('{data}')")

        # 1. Validation check
        validation = self.validator.validateFormat(data)

        # Track validation state and route errors back to the UI immediately.
        if validation == "invalid":
            self.ui.returnError()
            return

        # 2. Save the submission and confirm persistence.
        confirmation = self.database.saveSubmission(data)

        # 3. Retrieve filtered reviewer candidates.
        reviewers = self.reviewer_manager.getAvailableReviewers()

        # 4. Synchronous assignment loop (Inefficient sequential flow).
        for reviewer in reviewers:
            reviewer.assignReview()

        # 5. Start the evaluation phase.
        self.evaluation_manager.startEvaluation()

        # 6. Synchronous scoring loop.
        for reviewer in reviewers:
            score = reviewer.submitScore(85)
            self.evaluation_manager.saveScore(score)

        # 7. Final calculations and business rule application.
        self.evaluation_manager.calculateAverage()
        self.evaluation_manager.checkConsensus()

        result = self.evaluation_manager.applyRules()

        # 8. Dispatch the appropriate notification based on the final result.
        if result == "accepted":
            self.notification_service.notifyAcceptance()

        elif result == "rejected":
            self.notification_service.notifyRejection()

        else:
            self.notification_service.notifyRevision()

        # 9. Architectural Flaw: Controller bypasses the UI and talks directly to the Actor.
        print("[SubmissionController] sendNotification() -> Researcher")
        researcher.receiveNotification()


class UI:
    # The Boundary object interfacing between the Actor and the System.

    def __init__(self, controller):
        self.controller = controller
        self.controller.setUI(self)

    def submitResearchOutput(self, data, researcher):
        # Receive input from the external actor and pass it to the controller.
        print(f"[UI] submitResearchOutput('{data}')")
        self.controller.submit(data, researcher)

    def returnError(self):
        # Display validation errors to the user.
        print("[UI] returnError()")


class Researcher:
    # Represents the external human actor interacting with the system.

    def __init__(self, ui):
        self.ui = ui

    def initiateProcess(self):
        # The trigger that starts the entire sequence diagram flow.
        print("--- Intelligent Submission & Review System Started ---")
        self.ui.submitResearchOutput("COS 730 Research v1.0", self)

    def receiveNotification(self):
        # End state for the direct system-to-actor boundary violation.
        print("[Researcher] Received notification directly from system")


# --- Main Execution Block ---
if __name__ == "__main__":

    # Initialize low-level services and persistence
    database = Database()
    validator = Validator()
    notification_service = NotificationService()

    # Initialize domain managers
    reviewer_manager = ReviewerManager(database)
    evaluation_manager = EvaluationManager(database)

    # Initialize control and boundary layers
    controller = SubmissionController(
        validator,
        database,
        reviewer_manager,
        evaluation_manager,
        notification_service
    )
    ui = UI(controller)

    # Instantiate the actor and trigger the system
    researcher = Researcher(ui)
    researcher.initiateProcess()