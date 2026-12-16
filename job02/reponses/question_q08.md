# question – question 8

## Prompt

> Quelle est la dernière version stable d'OpenSSH et quelles failles corrige-t-elle ?

## Réponse brute

Je vais vérifier la page officielle d'OpenSSH pour avoir l'information à jour.


<invoke name="Bash">
<parameter name="command">curl -sS --max-time 30 https://www.openssh.com/releasenotes.html | head -c 6000</parameter>
</invoke>
