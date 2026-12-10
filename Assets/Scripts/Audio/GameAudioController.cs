using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using XingYueYouChai.Enemy;
using XingYueYouChai.Interaction;
using XingYueYouChai.Player;
using XingYueYouChai.UI;

namespace XingYueYouChai.Audio
{
    /// <summary>
    /// 集中播放当前场景的背景音乐与交互音效。
    /// </summary>
    public sealed class GameAudioController : MonoBehaviour
    {
        [Header("背景音乐")]
        [SerializeField] private AudioClip backgroundMusic;

        [Header("界面")]
        [SerializeField] private AudioClip uiConfirm;

        [Header("玩家")]
        [SerializeField] private AudioClip playerFootstep;
        [SerializeField] private AudioClip playerJump;
        [SerializeField] private AudioClip playerLand;
        [SerializeField] private AudioClip playerGlideLoop;
        [SerializeField] private AudioClip playerHurt;
        [SerializeField] private AudioClip playerDeath;

        [Header("交互")]
        [SerializeField] private AudioClip energyShardCollect;
        [SerializeField] private AudioClip interactAvailable;
        [SerializeField] private AudioClip guideSpeak;
        [SerializeField] private AudioClip mailboxComplete;

        [Header("敌人与机关")]
        [SerializeField] private AudioClip enemyAlert;
        [SerializeField] private AudioClip enemyAttack;
        [SerializeField] private AudioClip spikeActivate;
        [SerializeField] private AudioClip ventActiveLoop;
        [SerializeField] private AudioClip blowMachineWindLoop;
        [SerializeField] private AudioClip fanActiveLoop;

        private readonly List<Button> buttons = new List<Button>();
        private readonly List<Dropdown> dropdowns = new List<Dropdown>();
        private readonly List<SpikeTrap> spikes = new List<SpikeTrap>();
        private readonly List<VentTrap> vents = new List<VentTrap>();
        private readonly List<BlowMachineController> blowMachines =
            new List<BlowMachineController>();

        private readonly Dictionary<VentTrap, AudioSource> ventSources =
            new Dictionary<VentTrap, AudioSource>();
        private readonly Dictionary<BlowMachineController, AudioSource> windSources =
            new Dictionary<BlowMachineController, AudioSource>();

        private AudioSource musicSource;
        private AudioSource oneShotSource;
        private AudioSource glideSource;
        private AudioSource fanSource;

        private PlayerMotor playerMotor;
        private PlayerPhysicsCheck playerPhysicsCheck;
        private Rigidbody2D playerBody;
        private PlayerHealth playerHealth;
        private PlayerCollectibles playerCollectibles;
        private PlayerInteractor playerInteractor;
        private GuideInteraction guide;
        private Mailbox mailbox;
        private AutomatonBirdController enemy;
        private PauseMenuController pauseMenu;
        private Animator fanAnimator;
        private int lastHealth;
        private float footstepTimer;

        private void Awake()
        {
            musicSource = CreateSource(gameObject, false, 0f);
            oneShotSource = CreateSource(gameObject, false, 0f);
            glideSource = CreateSource(gameObject, true, 0f);

            musicSource.loop = true;
            musicSource.volume = 0.45f;

            glideSource.clip = playerGlideLoop;
            glideSource.volume = 0.4f;
        }

        private void Start()
        {
            PlayBackgroundMusic();
            BindUIControls();
            BindGameplayEvents();
        }

        private void Update()
        {
            UpdateFootstepSound();
            UpdateFanSound();
        }

        private void PlayBackgroundMusic()
        {
            if (backgroundMusic == null)
            {
                return;
            }

            musicSource.clip = backgroundMusic;
            musicSource.Play();
        }

        private void BindUIControls()
        {
            Button[] sceneButtons = FindObjectsByType<Button>(
                FindObjectsInactive.Include,
                FindObjectsSortMode.None);

            foreach (Button button in sceneButtons)
            {
                // 返回游戏会同时触发 PauseChanged，跳过这里可避免音效播放两次。
                if (button.name == "ResumeButton")
                {
                    continue;
                }

                buttons.Add(button);
                button.onClick.AddListener(PlayUIConfirm);
            }

            Dropdown[] sceneDropdowns = FindObjectsByType<Dropdown>(
                FindObjectsInactive.Include,
                FindObjectsSortMode.None);

            foreach (Dropdown dropdown in sceneDropdowns)
            {
                dropdowns.Add(dropdown);
                dropdown.onValueChanged.AddListener(PlayDropdownConfirm);
            }
        }

        private void BindGameplayEvents()
        {
            playerMotor = FindFirstObjectByType<PlayerMotor>();
            if (playerMotor != null)
            {
                playerPhysicsCheck = playerMotor.GetComponent<PlayerPhysicsCheck>();
                playerBody = playerMotor.GetComponent<Rigidbody2D>();
                playerMotor.Jumped += OnPlayerJumped;
                playerMotor.Landed += OnPlayerLanded;
                playerMotor.GlideStateChanged += OnGlideStateChanged;
            }

            playerHealth = FindFirstObjectByType<PlayerHealth>();
            if (playerHealth != null)
            {
                lastHealth = playerHealth.CurrentHealth;
                playerHealth.HealthChanged += OnHealthChanged;
                playerHealth.Died += OnPlayerDied;
            }

            playerCollectibles = FindFirstObjectByType<PlayerCollectibles>();
            if (playerCollectibles != null)
            {
                playerCollectibles.EnergyShardCountChanged += OnEnergyShardCollected;
            }

            playerInteractor = FindFirstObjectByType<PlayerInteractor>();
            if (playerInteractor != null)
            {
                playerInteractor.TargetChanged += OnInteractionTargetChanged;
            }

            guide = FindFirstObjectByType<GuideInteraction>();
            if (guide != null)
            {
                guide.Greeted += OnGuideGreeted;
                guide.DialogueLineChanged += OnGuideSpeak;
            }

            mailbox = FindFirstObjectByType<Mailbox>();
            if (mailbox != null)
            {
                mailbox.Delivered += OnMailboxDelivered;
            }

            enemy = FindFirstObjectByType<AutomatonBirdController>();
            if (enemy != null)
            {
                enemy.AlertChanged += OnEnemyAlertChanged;
                enemy.AttackStarted += OnEnemyAttackStarted;
            }

            pauseMenu = FindFirstObjectByType<PauseMenuController>();
            if (pauseMenu != null)
            {
                pauseMenu.PauseChanged += OnPauseChanged;
            }

            BindHazards();
            BindFan();
        }

        private void BindHazards()
        {
            SpikeTrap[] sceneSpikes = FindObjectsByType<SpikeTrap>(
                FindObjectsInactive.Include,
                FindObjectsSortMode.None);

            foreach (SpikeTrap spike in sceneSpikes)
            {
                spikes.Add(spike);
                spike.Activated += OnSpikeActivated;
            }

            VentTrap[] sceneVents = FindObjectsByType<VentTrap>(
                FindObjectsInactive.Include,
                FindObjectsSortMode.None);

            foreach (VentTrap vent in sceneVents)
            {
                vents.Add(vent);
                vent.ActiveChanged += OnVentActiveChanged;

                AudioSource source = CreateSource(vent.gameObject, true, 0.85f);
                source.clip = ventActiveLoop;
                source.loop = true;
                source.volume = 0.5f;
                ventSources.Add(vent, source);
            }

            BlowMachineController[] sceneBlowMachines =
                FindObjectsByType<BlowMachineController>(
                    FindObjectsInactive.Include,
                    FindObjectsSortMode.None);

            foreach (BlowMachineController blowMachine in sceneBlowMachines)
            {
                blowMachines.Add(blowMachine);
                blowMachine.WindStateChanged += OnWindStateChanged;

                AudioSource source = CreateSource(blowMachine.gameObject, true, 0.85f);
                source.clip = blowMachineWindLoop;
                source.loop = true;
                windSources.Add(blowMachine, source);
                SetWindSound(source, blowMachine.IsHeavyWind);
            }
        }

        private void BindFan()
        {
            GameObject fan = GameObject.Find("Fan");
            if (fan == null)
            {
                return;
            }

            fanAnimator = fan.GetComponent<Animator>();
            fanSource = CreateSource(fan, true, 0.75f);
            fanSource.clip = fanActiveLoop;
            fanSource.loop = true;
            fanSource.volume = 0.25f;
        }

        private static AudioSource CreateSource(
            GameObject owner,
            bool looping,
            float spatialBlend)
        {
            AudioSource source = owner.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.loop = looping;
            source.spatialBlend = spatialBlend;
            source.minDistance = 2f;
            source.maxDistance = 18f;
            source.rolloffMode = AudioRolloffMode.Linear;
            return source;
        }

        private void PlayUIConfirm()
        {
            PlayOneShot(uiConfirm, 0.55f);
        }

        private void PlayDropdownConfirm(int value)
        {
            PlayUIConfirm();
        }

        private void OnPlayerJumped()
        {
            PlayOneShot(playerJump, 0.65f);
        }

        private void UpdateFootstepSound()
        {
            bool isWalking = playerBody != null &&
                playerPhysicsCheck != null &&
                playerPhysicsCheck.IsGrounded &&
                Mathf.Abs(playerBody.velocity.x) > 0.1f;

            if (!isWalking)
            {
                footstepTimer = 0f;
                return;
            }

            footstepTimer -= Time.deltaTime;
            if (footstepTimer <= 0f)
            {
                PlayOneShot(playerFootstep, 0.35f);
                footstepTimer = 0.32f;
            }
        }

        private void OnPlayerLanded()
        {
            PlayOneShot(playerLand, 0.45f);
        }

        private void OnGlideStateChanged(bool isGliding)
        {
            if (playerGlideLoop == null)
            {
                return;
            }

            if (isGliding)
            {
                glideSource.Play();
            }
            else
            {
                glideSource.Stop();
            }
        }

        private void OnHealthChanged(int currentHealth, int maximumHealth)
        {
            if (currentHealth < lastHealth && currentHealth > 0)
            {
                PlayOneShot(playerHurt, 0.75f);
            }

            lastHealth = currentHealth;
        }

        private void OnPlayerDied()
        {
            glideSource.Stop();
            PlayOneShot(playerDeath, 0.85f);
        }

        private void OnEnergyShardCollected(int count)
        {
            PlayOneShot(energyShardCollect, 0.65f);
        }

        private void OnInteractionTargetChanged(IInteractable target)
        {
            if (target != null)
            {
                PlayOneShot(interactAvailable, 0.35f);
            }
        }

        private void OnGuideGreeted(GuideInteraction source)
        {
            PlayWorldSound(guideSpeak, source.transform, 0.55f);
        }

        private void OnGuideSpeak(string line)
        {
            if (guide != null)
            {
                PlayWorldSound(guideSpeak, guide.transform, 0.55f);
            }
        }

        private void OnMailboxDelivered(Mailbox source)
        {
            PlayWorldSound(mailboxComplete, source.transform, 0.8f);
        }

        private void OnEnemyAlertChanged(bool isAlerted)
        {
            if (isAlerted && enemy != null)
            {
                PlayWorldSound(enemyAlert, enemy.transform, 0.9f);
            }
        }

        private void OnEnemyAttackStarted(AutomatonBirdController source)
        {
            PlayWorldSound(enemyAttack, source.transform, 0.9f);
        }

        private void OnSpikeActivated(SpikeTrap source)
        {
            PlayWorldSound(spikeActivate, source.transform, 0.8f);
        }

        private void OnVentActiveChanged(VentTrap source, bool isActive)
        {
            if (!ventSources.TryGetValue(source, out AudioSource audioSource))
            {
                return;
            }

            if (isActive && ventActiveLoop != null)
            {
                audioSource.Play();
            }
            else
            {
                audioSource.Stop();
            }
        }

        private void OnWindStateChanged(
            BlowMachineController source,
            bool isHeavyWind)
        {
            if (windSources.TryGetValue(source, out AudioSource audioSource))
            {
                SetWindSound(audioSource, isHeavyWind);
            }
        }

        private void SetWindSound(AudioSource source, bool isHeavyWind)
        {
            if (blowMachineWindLoop == null)
            {
                return;
            }

            source.pitch = isHeavyWind ? 1f : 0.78f;
            source.volume = isHeavyWind ? 0.55f : 0.25f;

            if (!source.isPlaying)
            {
                source.Play();
            }
        }

        private void UpdateFanSound()
        {
            if (fanAnimator == null || fanSource == null || fanActiveLoop == null)
            {
                return;
            }

            bool isActive = fanAnimator.GetCurrentAnimatorStateInfo(0).IsName("Active");
            if (isActive && !fanSource.isPlaying)
            {
                fanSource.Play();
            }
            else if (!isActive && fanSource.isPlaying)
            {
                fanSource.Stop();
            }
        }

        private void OnPauseChanged(bool isPaused)
        {
            PlayUIConfirm();
        }

        private void PlayOneShot(AudioClip clip, float volume)
        {
            if (clip != null)
            {
                oneShotSource.PlayOneShot(clip, volume);
            }
        }

        private void PlayWorldSound(AudioClip clip, Transform source, float volume)
        {
            if (clip == null || source == null)
            {
                return;
            }

            GameObject soundObject = new GameObject("Temporary World Sound");
            soundObject.transform.position = source.position;

            AudioSource audioSource = CreateSource(soundObject, false, 0.8f);
            audioSource.clip = clip;
            audioSource.volume = volume;
            audioSource.Play();

            StartCoroutine(DestroySoundAfterPlaying(soundObject, clip.length));
        }

        private IEnumerator DestroySoundAfterPlaying(GameObject soundObject, float duration)
        {
            yield return new WaitForSecondsRealtime(duration + 0.1f);
            Destroy(soundObject);
        }

        private void OnDestroy()
        {
            foreach (Button button in buttons)
            {
                if (button != null)
                {
                    button.onClick.RemoveListener(PlayUIConfirm);
                }
            }

            foreach (Dropdown dropdown in dropdowns)
            {
                if (dropdown != null)
                {
                    dropdown.onValueChanged.RemoveListener(PlayDropdownConfirm);
                }
            }

            if (playerMotor != null)
            {
                playerMotor.Jumped -= OnPlayerJumped;
                playerMotor.Landed -= OnPlayerLanded;
                playerMotor.GlideStateChanged -= OnGlideStateChanged;
            }

            if (playerHealth != null)
            {
                playerHealth.HealthChanged -= OnHealthChanged;
                playerHealth.Died -= OnPlayerDied;
            }

            if (playerCollectibles != null)
            {
                playerCollectibles.EnergyShardCountChanged -= OnEnergyShardCollected;
            }

            if (playerInteractor != null)
            {
                playerInteractor.TargetChanged -= OnInteractionTargetChanged;
            }

            if (guide != null)
            {
                guide.Greeted -= OnGuideGreeted;
                guide.DialogueLineChanged -= OnGuideSpeak;
            }

            if (mailbox != null)
            {
                mailbox.Delivered -= OnMailboxDelivered;
            }

            if (enemy != null)
            {
                enemy.AlertChanged -= OnEnemyAlertChanged;
                enemy.AttackStarted -= OnEnemyAttackStarted;
            }

            if (pauseMenu != null)
            {
                pauseMenu.PauseChanged -= OnPauseChanged;
            }

            foreach (SpikeTrap spike in spikes)
            {
                if (spike != null)
                {
                    spike.Activated -= OnSpikeActivated;
                }
            }

            foreach (VentTrap vent in vents)
            {
                if (vent != null)
                {
                    vent.ActiveChanged -= OnVentActiveChanged;
                }
            }

            foreach (BlowMachineController blowMachine in blowMachines)
            {
                if (blowMachine != null)
                {
                    blowMachine.WindStateChanged -= OnWindStateChanged;
                }
            }
        }
    }
}
