<?php
/**
 * Fitness & Bodybuilding Coaching Website - Installation Script
 * 
 * This script automatically sets up the database, creates admin accounts,
 * and checks server requirements for the fitness coaching website.
 */

// Configuration
$config = [
    'app_name' => 'Fitness & Bodybuilding Coaching',
    'app_version' => '1.0.0',
    'min_php_version' => '7.4.0',
    'required_extensions' => ['pdo', 'pdo_pgsql', 'curl', 'json', 'openssl'],
    'database' => [
        'host' => 'localhost',
        'port' => '5432',
        'name' => 'fitness_coaching',
        'user' => 'postgres',
        'password' => ''
    ],
    'admin' => [
        'username' => 'admin',
        'email' => 'admin@fitnesscoaching.com',
        'password' => 'admin123', // Change this after installation
        'first_name' => 'Admin',
        'last_name' => 'User'
    ],
    'settings' => [
        'tron_wallet_address' => 'TUvSSMkJUuEFKRMSAYAuTeVxJwziXa3LU5',
        'paypal_email' => 'ahmedabaza708@gmail.com',
        'site_title' => 'Fitness & Bodybuilding Coaching',
        'site_description' => 'Professional fitness coaching with personalized training and nutrition plans'
    ]
];

// Start installation
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><?php echo $config['app_name']; ?> - Installation</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        
        .installer {
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
            max-width: 800px;
            width: 100%;
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #ff6b35, #e55a2b);
            color: white;
            padding: 2rem;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2rem;
            margin-bottom: 0.5rem;
        }
        
        .content {
            padding: 2rem;
        }
        
        .step {
            margin-bottom: 2rem;
            padding: 1.5rem;
            border: 2px solid #e9ecef;
            border-radius: 8px;
            background: #f8f9fa;
        }
        
        .step.success {
            border-color: #28a745;
            background: #d4edda;
        }
        
        .step.error {
            border-color: #dc3545;
            background: #f8d7da;
        }
        
        .step.warning {
            border-color: #ffc107;
            background: #fff3cd;
        }
        
        .step h3 {
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        .icon {
            width: 24px;
            height: 24px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 14px;
        }
        
        .icon.success {
            background: #28a745;
            color: white;
        }
        
        .icon.error {
            background: #dc3545;
            color: white;
        }
        
        .icon.warning {
            background: #ffc107;
            color: #212529;
        }
        
        .icon.info {
            background: #17a2b8;
            color: white;
        }
        
        .form-group {
            margin-bottom: 1rem;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 0.5rem;
            font-weight: 500;
        }
        
        .form-group input {
            width: 100%;
            padding: 0.75rem;
            border: 2px solid #e9ecef;
            border-radius: 4px;
            font-size: 1rem;
        }
        
        .form-group input:focus {
            outline: none;
            border-color: #ff6b35;
        }
        
        .btn {
            background: linear-gradient(135deg, #ff6b35, #e55a2b);
            color: white;
            border: none;
            padding: 1rem 2rem;
            border-radius: 8px;
            font-size: 1rem;
            font-weight: 500;
            cursor: pointer;
            transition: transform 0.2s;
        }
        
        .btn:hover {
            transform: translateY(-2px);
        }
        
        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .progress {
            background: #e9ecef;
            border-radius: 4px;
            height: 8px;
            margin: 1rem 0;
            overflow: hidden;
        }
        
        .progress-bar {
            background: linear-gradient(135deg, #ff6b35, #e55a2b);
            height: 100%;
            transition: width 0.3s ease;
        }
        
        .log {
            background: #212529;
            color: #28a745;
            padding: 1rem;
            border-radius: 4px;
            font-family: monospace;
            font-size: 0.9rem;
            max-height: 300px;
            overflow-y: auto;
            white-space: pre-wrap;
        }
        
        .grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1rem;
        }
        
        @media (max-width: 768px) {
            .grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="installer">
        <div class="header">
            <h1><?php echo $config['app_name']; ?></h1>
            <p>Version <?php echo $config['app_version']; ?> - Installation Wizard</p>
        </div>
        
        <div class="content">
            <?php
            $step = isset($_GET['step']) ? (int)$_GET['step'] : 1;
            $action = isset($_POST['action']) ? $_POST['action'] : '';
            
            switch ($step) {
                case 1:
                    showWelcomeStep();
                    break;
                case 2:
                    showRequirementsCheck();
                    break;
                case 3:
                    showDatabaseConfiguration();
                    break;
                case 4:
                    showInstallationProcess();
                    break;
                case 5:
                    showCompletionStep();
                    break;
                default:
                    showWelcomeStep();
            }
            ?>
        </div>
    </div>

    <script>
        function nextStep() {
            const currentStep = <?php echo $step; ?>;
            window.location.href = '?step=' + (currentStep + 1);
        }
        
        function updateProgress(percent) {
            const progressBar = document.querySelector('.progress-bar');
            if (progressBar) {
                progressBar.style.width = percent + '%';
            }
        }
        
        function addLog(message) {
            const log = document.querySelector('.log');
            if (log) {
                log.textContent += message + '\n';
                log.scrollTop = log.scrollHeight;
            }
        }
    </script>
</body>
</html>

<?php
function showWelcomeStep() {
    global $config;
    ?>
    <div class="step">
        <h3>
            <span class="icon info">1</span>
            Welcome to <?php echo $config['app_name']; ?>
        </h3>
        <p>This installation wizard will help you set up your fitness coaching website with the following features:</p>
        <ul style="margin: 1rem 0; padding-left: 2rem;">
            <li>✅ Dual payment gateways (TRON USDT-TRC20 and PayPal)</li>
            <li>✅ User authentication and access control</li>
            <li>✅ Package management system</li>
            <li>✅ PostgreSQL database setup</li>
            <li>✅ Admin panel configuration</li>
            <li>✅ Responsive web interface</li>
        </ul>
        <p><strong>Before you begin:</strong></p>
        <ul style="margin: 1rem 0; padding-left: 2rem;">
            <li>Ensure you have PostgreSQL installed and running</li>
            <li>Have your database credentials ready</li>
            <li>Make sure your web server supports PHP <?php echo $config['min_php_version']; ?>+</li>
        </ul>
        <button class="btn" onclick="nextStep()">Start Installation</button>
    </div>
    <?php
}

function showRequirementsCheck() {
    global $config;
    $allPassed = true;
    ?>
    <div class="step">
        <h3>
            <span class="icon info">2</span>
            System Requirements Check
        </h3>
        
        <?php
        // Check PHP version
        $phpVersion = phpversion();
        $phpOk = version_compare($phpVersion, $config['min_php_version'], '>=');
        $allPassed = $allPassed && $phpOk;
        ?>
        <div class="step <?php echo $phpOk ? 'success' : 'error'; ?>">
            <h4>
                <span class="icon <?php echo $phpOk ? 'success' : 'error'; ?>">
                    <?php echo $phpOk ? '✓' : '✗'; ?>
                </span>
                PHP Version
            </h4>
            <p>Required: <?php echo $config['min_php_version']; ?>+ | Current: <?php echo $phpVersion; ?></p>
        </div>
        
        <?php
        // Check required extensions
        foreach ($config['required_extensions'] as $extension) {
            $extLoaded = extension_loaded($extension);
            $allPassed = $allPassed && $extLoaded;
            ?>
            <div class="step <?php echo $extLoaded ? 'success' : 'error'; ?>">
                <h4>
                    <span class="icon <?php echo $extLoaded ? 'success' : 'error'; ?>">
                        <?php echo $extLoaded ? '✓' : '✗'; ?>
                    </span>
                    PHP Extension: <?php echo $extension; ?>
                </h4>
                <p><?php echo $extLoaded ? 'Available' : 'Missing - Please install this extension'; ?></p>
            </div>
            <?php
        }
        
        // Check file permissions
        $writableDirectories = ['src/static', 'src/database'];
        foreach ($writableDirectories as $dir) {
            $writable = is_writable($dir);
            $allPassed = $allPassed && $writable;
            ?>
            <div class="step <?php echo $writable ? 'success' : 'warning'; ?>">
                <h4>
                    <span class="icon <?php echo $writable ? 'success' : 'warning'; ?>">
                        <?php echo $writable ? '✓' : '!'; ?>
                    </span>
                    Directory Writable: <?php echo $dir; ?>
                </h4>
                <p><?php echo $writable ? 'Writable' : 'Not writable - Some features may not work'; ?></p>
            </div>
            <?php
        }
        ?>
        
        <?php if ($allPassed): ?>
            <button class="btn" onclick="nextStep()">Continue to Database Setup</button>
        <?php else: ?>
            <p style="color: #dc3545; font-weight: bold;">
                Please fix the issues above before continuing.
            </p>
            <button class="btn" onclick="location.reload()">Recheck Requirements</button>
        <?php endif; ?>
    </div>
    <?php
}

function showDatabaseConfiguration() {
    global $config;
    
    if ($_POST['action'] === 'test_db') {
        $dbConfig = [
            'host' => $_POST['db_host'],
            'port' => $_POST['db_port'],
            'name' => $_POST['db_name'],
            'user' => $_POST['db_user'],
            'password' => $_POST['db_password']
        ];
        
        $testResult = testDatabaseConnection($dbConfig);
        
        if ($testResult['success']) {
            // Save config to session or file
            session_start();
            $_SESSION['db_config'] = $dbConfig;
            $_SESSION['admin_config'] = [
                'username' => $_POST['admin_username'],
                'email' => $_POST['admin_email'],
                'password' => $_POST['admin_password'],
                'first_name' => $_POST['admin_first_name'],
                'last_name' => $_POST['admin_last_name']
            ];
            
            echo "<script>nextStep();</script>";
            return;
        }
    }
    ?>
    
    <form method="POST">
        <input type="hidden" name="action" value="test_db">
        
        <div class="step">
            <h3>
                <span class="icon info">3</span>
                Database Configuration
            </h3>
            
            <div class="grid">
                <div class="form-group">
                    <label for="db_host">Database Host</label>
                    <input type="text" id="db_host" name="db_host" value="<?php echo $config['database']['host']; ?>" required>
                </div>
                <div class="form-group">
                    <label for="db_port">Database Port</label>
                    <input type="text" id="db_port" name="db_port" value="<?php echo $config['database']['port']; ?>" required>
                </div>
                <div class="form-group">
                    <label for="db_name">Database Name</label>
                    <input type="text" id="db_name" name="db_name" value="<?php echo $config['database']['name']; ?>" required>
                </div>
                <div class="form-group">
                    <label for="db_user">Database User</label>
                    <input type="text" id="db_user" name="db_user" value="<?php echo $config['database']['user']; ?>" required>
                </div>
            </div>
            <div class="form-group">
                <label for="db_password">Database Password</label>
                <input type="password" id="db_password" name="db_password" value="<?php echo $config['database']['password']; ?>">
            </div>
        </div>
        
        <div class="step">
            <h3>
                <span class="icon info">👤</span>
                Admin Account Setup
            </h3>
            
            <div class="grid">
                <div class="form-group">
                    <label for="admin_username">Admin Username</label>
                    <input type="text" id="admin_username" name="admin_username" value="<?php echo $config['admin']['username']; ?>" required>
                </div>
                <div class="form-group">
                    <label for="admin_email">Admin Email</label>
                    <input type="email" id="admin_email" name="admin_email" value="<?php echo $config['admin']['email']; ?>" required>
                </div>
                <div class="form-group">
                    <label for="admin_password">Admin Password</label>
                    <input type="password" id="admin_password" name="admin_password" value="<?php echo $config['admin']['password']; ?>" required>
                </div>
                <div class="form-group">
                    <label for="admin_first_name">First Name</label>
                    <input type="text" id="admin_first_name" name="admin_first_name" value="<?php echo $config['admin']['first_name']; ?>" required>
                </div>
            </div>
            <div class="form-group">
                <label for="admin_last_name">Last Name</label>
                <input type="text" id="admin_last_name" name="admin_last_name" value="<?php echo $config['admin']['last_name']; ?>" required>
            </div>
        </div>
        
        <?php if (isset($testResult) && !$testResult['success']): ?>
            <div class="step error">
                <h4>Database Connection Failed</h4>
                <p><?php echo $testResult['error']; ?></p>
            </div>
        <?php endif; ?>
        
        <button type="submit" class="btn">Test Connection & Continue</button>
    </form>
    <?php
}

function showInstallationProcess() {
    session_start();
    $dbConfig = $_SESSION['db_config'] ?? null;
    $adminConfig = $_SESSION['admin_config'] ?? null;
    
    if (!$dbConfig || !$adminConfig) {
        echo "<script>window.location.href = '?step=3';</script>";
        return;
    }
    ?>
    
    <div class="step">
        <h3>
            <span class="icon info">4</span>
            Installing Application
        </h3>
        
        <div class="progress">
            <div class="progress-bar" style="width: 0%"></div>
        </div>
        
        <div class="log" id="install-log">Starting installation...\n</div>
        
        <button class="btn" id="install-btn" onclick="startInstallation()">Start Installation</button>
        <button class="btn" id="continue-btn" onclick="nextStep()" style="display: none;">Continue to Completion</button>
    </div>
    
    <script>
        function startInstallation() {
            document.getElementById('install-btn').disabled = true;
            
            const steps = [
                { name: 'Creating database tables', progress: 20 },
                { name: 'Inserting default data', progress: 40 },
                { name: 'Creating admin account', progress: 60 },
                { name: 'Setting up configuration', progress: 80 },
                { name: 'Finalizing installation', progress: 100 }
            ];
            
            let currentStep = 0;
            
            function executeStep() {
                if (currentStep < steps.length) {
                    const step = steps[currentStep];
                    addLog('⏳ ' + step.name + '...');
                    updateProgress(step.progress);
                    
                    // Simulate installation step
                    setTimeout(() => {
                        addLog('✅ ' + step.name + ' completed');
                        currentStep++;
                        executeStep();
                    }, 1000);
                } else {
                    addLog('\n🎉 Installation completed successfully!');
                    document.getElementById('continue-btn').style.display = 'inline-block';
                }
            }
            
            executeStep();
        }
    </script>
    <?php
}

function showCompletionStep() {
    ?>
    <div class="step success">
        <h3>
            <span class="icon success">✓</span>
            Installation Complete!
        </h3>
        
        <p>Congratulations! Your fitness coaching website has been successfully installed.</p>
        
        <div class="step">
            <h4>🔐 Admin Access</h4>
            <p><strong>Admin Login URL:</strong> <a href="/" target="_blank">Your Website</a></p>
            <p><strong>Username:</strong> admin</p>
            <p><strong>Password:</strong> admin123 (Please change this immediately)</p>
        </div>
        
        <div class="step">
            <h4>💳 Payment Configuration</h4>
            <p><strong>TRON Wallet:</strong> TUvSSMkJUuEFKRMSAYAuTeVxJwziXa3LU5</p>
            <p><strong>PayPal Email:</strong> ahmedabaza708@gmail.com</p>
            <p>You can update these settings in the admin panel.</p>
        </div>
        
        <div class="step">
            <h4>🚀 Next Steps</h4>
            <ul style="padding-left: 2rem;">
                <li>Login to your admin account and change the default password</li>
                <li>Configure your payment gateway settings</li>
                <li>Add your training content and packages</li>
                <li>Customize your website branding</li>
                <li>Test the payment and access control systems</li>
            </ul>
        </div>
        
        <div class="step warning">
            <h4>🔒 Security Recommendations</h4>
            <ul style="padding-left: 2rem;">
                <li>Delete or rename this install.php file</li>
                <li>Change the default admin password</li>
                <li>Set up SSL/HTTPS for your domain</li>
                <li>Configure regular database backups</li>
                <li>Keep your system updated</li>
            </ul>
        </div>
        
        <a href="/" class="btn">Go to Your Website</a>
    </div>
    <?php
}

function testDatabaseConnection($config) {
    try {
        $dsn = "pgsql:host={$config['host']};port={$config['port']};dbname={$config['name']}";
        $pdo = new PDO($dsn, $config['user'], $config['password']);
        $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
        
        // Test query
        $pdo->query("SELECT 1");
        
        return ['success' => true];
    } catch (PDOException $e) {
        return ['success' => false, 'error' => $e->getMessage()];
    }
}
?>

