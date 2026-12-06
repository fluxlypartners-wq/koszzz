git clone https://github.com/fluxlypartners-wq/koszzz.git
cd koszzz
unzip -q basketball-injury-intelligence.zip
cp -R basketball-injury-intelligence/. .
rm -rf basketball-injury-intelligence basketball-injury-intelligence.zip
git add -A
git commit -m "Add basketball injury bot"
git push origin main
