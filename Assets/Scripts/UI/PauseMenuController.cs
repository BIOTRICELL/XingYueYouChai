using System;
using UnityEngine;
using UnityEngine.InputSystem;

namespace XingYueYouChai.UI
{
    /// <summary>
    /// 按 Esc 暂停或继续游戏。
    /// </summary>
    public sealed class PauseMenuController : MonoBehaviour
    {
        [SerializeField] private GameObject pausePanel;
        [SerializeField] private GameObject settingsPanel;
        [SerializeField] private SettingsMenu settingsMenu;

        public bool IsPaused { get; private set; }

        public event Action<bool> PauseChanged;

        private void Start()
        {
            Time.timeScale = 1f;
            pausePanel.SetActive(false);
            settingsPanel.SetActive(false);
        }

        private void Update()
        {
            if (Keyboard.current == null || !Keyboard.current.escapeKey.wasPressedThisFrame)
            {
                return;
            }

            if (settingsPanel.activeSelf)
            {
                settingsMenu.CloseSettings();
            }
            else if (IsPaused)
            {
                ResumeGame();
            }
            else
            {
                PauseGame();
            }
        }

        public void PauseGame()
        {
            IsPaused = true;
            pausePanel.SetActive(true);
            settingsPanel.SetActive(false);
            Time.timeScale = 0f;
            PauseChanged?.Invoke(true);
        }

        public void ResumeGame()
        {
            IsPaused = false;
            pausePanel.SetActive(false);
            settingsPanel.SetActive(false);
            Time.timeScale = 1f;
            PauseChanged?.Invoke(false);
        }

        public void QuitGame()
        {
            Time.timeScale = 1f;
            Application.Quit();

#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#endif
        }

        private void OnDisable()
        {
            if (IsPaused)
            {
                Time.timeScale = 1f;
            }
        }
    }
}
