using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using XingYueYouChai.Input;
using XingYueYouChai.Interaction;
using XingYueYouChai.Player;
using XingYueYouChai.UI;

namespace XingYueYouChai.Level
{
    /// <summary>Handles the fall boundary and delivery result for a playable level.</summary>
    public sealed class DeliveryLevelFlow : MonoBehaviour
    {
        [SerializeField] private PlayerHealth player;
        [SerializeField] private Mailbox mailbox;
        [SerializeField] private PauseMenuController pauseMenu;
        [SerializeField] private Button pauseButton;
        [SerializeField] private RectTransform resultPanel;
        [SerializeField] private Text resultText;
        [SerializeField] private Text objectiveText;
        [SerializeField] private float fallBoundary = -8f;

        private PlayerInputReader playerInput;
        private bool finished;

        private void Awake()
        {
            playerInput = player.GetComponent<PlayerInputReader>();
        }

        private void OnEnable()
        {
            player.Died += OnPlayerDied;
            mailbox.Delivered += OnDelivered;
            pauseMenu.PauseChanged += SetPaused;
        }

        private void OnDisable()
        {
            player.Died -= OnPlayerDied;
            mailbox.Delivered -= OnDelivered;
            pauseMenu.PauseChanged -= SetPaused;
        }

        private void Update()
        {
            if (!finished && !pauseMenu.IsPaused && player.transform.position.y < fallBoundary)
            {
                player.TakeDamage(player.MaximumHealth);
            }
        }

        private void SetPaused(bool paused)
        {
            playerInput.enabled = !paused && !finished;
        }

        private void OnPlayerDied()
        {
            ShowResult("投递失败", "信件尚未送达");
        }

        private void OnDelivered(Mailbox deliveredMailbox)
        {
            player.GetComponent<PlayerMotor>().SetMovementLocked(true);
            ShowResult("投递完成", "信件已送达山门邮局");
        }

        private void ShowResult(string title, string objective)
        {
            finished = true;
            playerInput.enabled = false;
            pauseMenu.enabled = false;
            pauseButton.interactable = false;
            objectiveText.text = objective;
            resultText.text = title;
            resultPanel.gameObject.SetActive(true);
        }

        public void RestartLevel()
        {
            Time.timeScale = 1f;
            SceneManager.LoadScene(gameObject.scene.buildIndex);
        }

        public void ReturnToTitle()
        {
            Time.timeScale = 1f;
            SceneManager.LoadScene("StartMenu");
        }
    }
}
