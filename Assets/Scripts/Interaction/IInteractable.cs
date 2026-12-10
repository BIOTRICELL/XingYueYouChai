namespace XingYueYouChai.Interaction
{
    public interface IInteractable
    {
        bool CanInteract { get; }

        string InteractionPrompt { get; }

        void Interact(PlayerInteractor interactor);
    }
}
